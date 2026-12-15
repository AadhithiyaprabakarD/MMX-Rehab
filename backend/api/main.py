"""
Final MMX rehabilitation API.

Application layer around the already-tested MMX processing pipeline.
Raw uploaded videos are processed from a temporary file and removed
after processing.
"""

from __future__ import annotations

import asyncio
import base64
import os
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Literal, Optional

import cv2
from fastapi import FastAPI, File, Header, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from backend.api.email_verify import (
    _load_backend_env,
    send_verification_email,
    validate_email_for_signup,
)
from backend.api.security import (
    SlidingWindowRateLimiter,
    TTLCache,
    create_access_token,
    extract_bearer_token,
    verify_access_token,
)

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_image_landmarks,
    extract_world_landmarks,
)
from backend.mmx_kinematics.processor import MMXProcessor
from backend.mmx_kinematics.exercise_analyzer import ExerciseAnalyzer
from backend.mmx_kinematics.exercise_session import ExerciseSession
from backend.mmx_kinematics.exercise_definitions import (
    get_exercise_definition,
    list_exercises,
)
from backend.mmx_kinematics.multi_joint_analyzer import MultiJointAnalyzer
from backend.mmx_kinematics.multi_joint_exercise import (
    get_multi_joint_exercise,
    MULTI_JOINT_EXERCISES,
)
from backend.mmx_kinematics.database import ActorContext, Database

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "pose_landmarker" / "pose_landmarker_full.task"
DB_PATH = ROOT / "data" / "mmx_sessions.db"

app = FastAPI(
    title="MMX Rehabilitation API",
    version="1.0.0",
    description="Camera-based AI rehabilitation movement analysis.",
)

_load_backend_env()

_extra_origins = [
    o.strip()
    for o in os.environ.get("MMX_ALLOWED_ORIGINS", "").split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://11.12.144.70:5173",
        "http://localhost:3000",
        *_extra_origins,
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Accept", "Authorization", "x-mmx-role"],
)
app.add_middleware(GZipMiddleware, minimum_size=500)

rate_limiter = SlidingWindowRateLimiter()
response_cache = TTLCache(max_entries=256)
_inference_semaphore = asyncio.Semaphore(4)
MAX_ACTIVE_SESSIONS = 100
SESSION_IDLE_TTL_SECONDS = 1800.0
MAX_FRAME_BYTES = 5 * 1024 * 1024
MAX_VIDEO_BYTES = 50 * 1024 * 1024


@app.middleware("http")
async def security_and_rate_limit_middleware(request: Request, call_next):
    forwarded = request.headers.get("x-forwarded-for")
    client_ip = (
        forwarded.split(",")[0].strip()
        if forwarded
        else (request.client.host if request.client else "unknown")
    )
    path = request.url.path

    user_sub: Optional[str] = None
    auth_hdr = request.headers.get("authorization")
    if auth_hdr:
        try:
            tok = extract_bearer_token(auth_hdr)
            if tok:
                user_sub = verify_access_token(tok).get("sub")
        except HTTPException:
            user_sub = None

    if request.method != "OPTIONS":
        if path in ("/auth/login", "/auth/register", "/auth/request-verification"):
            allowed, retry_after = rate_limiter.check_dual(
                client_ip, user_sub, "auth", ip_limit=20, user_limit=10, window_seconds=60.0
            )
        elif path.startswith("/sessions/") and (path.endswith("/frame") or path.endswith("/video")):
            allowed, retry_after = rate_limiter.check_dual(
                client_ip, user_sub, "inference", ip_limit=60, user_limit=45, window_seconds=10.0
            )
        else:
            allowed, retry_after = rate_limiter.check_dual(
                client_ip, user_sub, "api", ip_limit=240, user_limit=180, window_seconds=60.0
            )

        if not allowed:
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Please slow down and retry shortly."},
                headers={"Retry-After": str(retry_after)},
            )

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    if path.startswith("/auth/"):
        response.headers["Cache-Control"] = "no-store"
    return response

_shared_detector: Optional[MediaPipePoseDetector] = None


def get_detector() -> MediaPipePoseDetector:
    global _shared_detector
    if _shared_detector is None:
        _shared_detector = MediaPipePoseDetector(
            MODEL_PATH,
            min_detection_confidence=0.40,
            min_presence_confidence=0.40,
            min_tracking_confidence=0.40,
        )
    return _shared_detector


@app.on_event("shutdown")
def shutdown_detector():
    global _shared_detector
    if _shared_detector is not None:
        try:
            _shared_detector.close()
        except Exception:
            pass
        _shared_detector = None

sessions: Dict[str, ExerciseSession] = {}
session_processors: Dict[str, MMXProcessor] = {}
session_last_active: Dict[str, float] = {}
session_owners: Dict[str, Optional[str]] = {}


def _evict_stale_sessions() -> None:
    now = time.monotonic()
    stale = [
        sid
        for sid, ts in list(session_last_active.items())
        if now - ts > SESSION_IDLE_TTL_SECONDS
    ]
    for sid in stale:
        sessions.pop(sid, None)
        session_processors.pop(sid, None)
        session_last_active.pop(sid, None)
        session_owners.pop(sid, None)


def _optional_auth_claims(authorization: Optional[str]) -> Optional[dict]:
    token = extract_bearer_token(authorization)
    if not token:
        return None
    return verify_access_token(token)


def _require_auth_claims(authorization: Optional[str]) -> dict:
    token = extract_bearer_token(authorization)
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return verify_access_token(token)


def _require_actor(authorization: Optional[str]) -> ActorContext:
    claims = _require_auth_claims(authorization)
    return ActorContext(
        username=str(claims["sub"]),
        role=str(claims["role"]),
        patient_id=claims.get("patient_id"),
    )


def _assert_session_owner(session_id: str, authorization: Optional[str]) -> None:
    owner = session_owners.get(session_id)
    if not owner:
        return
    claims = _require_auth_claims(authorization)
    if claims.get("role") != "physiotherapist" and claims.get("sub") != owner:
        raise HTTPException(status_code=403, detail="Not authorized to access this live session.")


class SessionCreate(BaseModel):
    exercise: str
    measurement_mode: Literal["2d", "3d", "auto"] = "3d"
    min_visibility: float = Field(default=0.60, ge=0.0, le=1.0)
    alpha: float = Field(default=0.1, gt=0.0, le=1.0)


def _exercise_is_multi_joint(exercise_id: str) -> bool:
    return exercise_id.strip().lower() in MULTI_JOINT_EXERCISES


def _build_session(req: SessionCreate):
    key = req.exercise.strip().lower()

    if _exercise_is_multi_joint(key):
        definition = get_multi_joint_exercise(key)
        analyzer = MultiJointAnalyzer(
            definition,
            ema_alpha=req.alpha,
            max_angle_change=45.0,
        )
    else:
        definition = get_exercise_definition(key)
        analyzer = ExerciseAnalyzer.from_definition(
            definition,
            ema_alpha=req.alpha,
            max_angle_change=45.0,
        )

    return ExerciseSession(analyzer)


def _serialize(value):
    """Convert NumPy/scalar values and nested structures to JSON-safe data."""
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass
    if isinstance(value, dict):
        return {str(k): _serialize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_serialize(v) for v in value]
    return value


@app.get("/health")
def health():
    _evict_stale_sessions()
    return {
        "status": "ok",
        "model_exists": MODEL_PATH.exists(),
        "active_sessions": len(sessions),
        "max_sessions": MAX_ACTIVE_SESSIONS,
    }


@app.get("/exercises")
def exercises():
    cached = response_cache.get("exercises")
    if cached is not None:
        return cached
    payload = {
        "single_joint": list_exercises(),
        "multi_joint": sorted(MULTI_JOINT_EXERCISES.keys()),
    }
    response_cache.set("exercises", payload, ttl_seconds=300.0)
    return payload


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=120)
    password: str = Field(min_length=6, max_length=128)


class VerificationRequest(BaseModel):
    username: str = Field(min_length=5, max_length=120)


class RegisterRequest(BaseModel):
    username: str = Field(min_length=5, max_length=120)
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=6, max_length=128)
    verification_code: str = Field(min_length=6, max_length=6)
    role: Literal["patient", "physiotherapist"] = "patient"


@app.post("/auth/request-verification")
def request_email_verification(req: VerificationRequest):
    try:
        norm_email = validate_email_for_signup(req.username, verify_mx=True)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    db = Database(DB_PATH)
    try:
        db.initialize()
        if db.get_user_by_username(norm_email) is not None:
            raise HTTPException(status_code=409, detail="Email is already registered.")
        code = db.create_email_verification(norm_email, ttl_seconds=600)
        try:
            delivery = send_verification_email(norm_email, code)
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc))
        return _serialize({
            "status": "verification_sent",
            "email": norm_email,
            "expires_in_seconds": 600,
            "delivered": bool(delivery.get("delivered", True)),
            "mode": delivery.get("mode", "smtp"),
        })
    finally:
        db.close()


@app.post("/auth/login")
def login(req: LoginRequest):
    locked, retry_after = rate_limiter.is_login_locked(req.username)
    if locked:
        raise HTTPException(
            status_code=429,
            detail="Account temporarily locked due to repeated failed login attempts.",
            headers={"Retry-After": str(retry_after)},
        )
    db = Database(DB_PATH)
    try:
        db.initialize()
        user = db.authenticate_user(req.username, req.password)
        if user is None:
            now_locked, lock_retry = rate_limiter.record_login_failure(req.username)
            db.log_security_event(
                "LOGIN_FAILED",
                req.username.strip().lower(),
                None,
                None,
                "Invalid credentials" if not now_locked else "Account locked after repeated failures",
            )
            if now_locked:
                raise HTTPException(
                    status_code=429,
                    detail="Too many failed login attempts. Try again later.",
                    headers={"Retry-After": str(lock_retry)},
                )
            raise HTTPException(status_code=401, detail="Invalid username or password")
        rate_limiter.clear_login_failures(req.username)
        token = create_access_token(user)
        return _serialize({"access_token": token, "token_type": "bearer", "user": user})
    finally:
        db.close()


@app.post("/auth/register")
def register(
    req: RegisterRequest,
    authorization: Optional[str] = Header(default=None),
):
    # Prevent unauthenticated privilege escalation to physiotherapist
    if req.role == "physiotherapist":
        claims = _optional_auth_claims(authorization)
        if not claims or claims.get("role") != "physiotherapist":
            raise HTTPException(
                status_code=403,
                detail="Only an authenticated physiotherapist can provision a physiotherapist account.",
            )
    try:
        norm_email = validate_email_for_signup(req.username, verify_mx=True)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    db = Database(DB_PATH)
    try:
        db.initialize()
        try:
            db.verify_email_code(norm_email, req.verification_code)
            user = db.create_user(
                username=norm_email,
                full_name=req.full_name,
                role=req.role,
                password=req.password,
            )
        except ValueError as exc:
            msg = str(exc)
            status_code = 409 if "already registered" in msg.lower() else 400
            raise HTTPException(status_code=status_code, detail=msg)
        response_cache.invalidate_prefix("patients")
        token = create_access_token(user)
        return _serialize({"access_token": token, "token_type": "bearer", "user": user})
    finally:
        db.close()


@app.get("/auth/me")
def auth_me(authorization: Optional[str] = Header(default=None)):
    claims = _require_auth_claims(authorization)
    db = Database(DB_PATH)
    try:
        db.initialize()
        user = db.get_user_by_username(claims["sub"])
        if user is None:
            raise HTTPException(status_code=401, detail="User account inactive or not found")
        return _serialize({"user": user})
    finally:
        db.close()


@app.get("/patients")
def list_patients(authorization: Optional[str] = Header(default=None)):
    actor = _require_actor(authorization)
    cached = response_cache.get("patients:all")
    if cached is not None and actor.role == "physiotherapist":
        return cached
    db = Database(DB_PATH)
    try:
        db.initialize()
        try:
            patients = db.rls_list_patients(actor)
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc))
        payload = _serialize({"count": len(patients), "patients": patients})
        response_cache.set("patients:all", payload, ttl_seconds=30.0)
        return payload
    finally:
        db.close()


@app.post("/sessions")
def create_session(
    request: SessionCreate,
    authorization: Optional[str] = Header(default=None),
):
    _evict_stale_sessions()
    if len(sessions) >= MAX_ACTIVE_SESSIONS:
        raise HTTPException(
            status_code=503,
            detail="Server at concurrent session capacity. Please retry shortly.",
        )
    claims = _optional_auth_claims(authorization)
    try:
        session = _build_session(request)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    session_id = uuid.uuid4().hex
    sessions[session_id] = session
    session_processors[session_id] = MMXProcessor(
        measurement_mode=request.measurement_mode,
        min_visibility=request.min_visibility,
        alpha=request.alpha,
    )
    session_last_active[session_id] = time.monotonic()
    session_owners[session_id] = str(claims["sub"]) if claims else None

    return {
        "session_id": session_id,
        "exercise": request.exercise,
        "status": "created",
    }


@app.get("/sessions/{session_id}")
def get_session(
    session_id: str,
    authorization: Optional[str] = Header(default=None),
):
    session = sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    _assert_session_owner(session_id, authorization)
    return _serialize(session.get_status())


@app.post("/sessions/{session_id}/reset")
def reset_session(
    session_id: str,
    authorization: Optional[str] = Header(default=None),
):
    session = sessions.get(session_id)
    processor = session_processors.get(session_id)
    if session is None or processor is None:
        raise HTTPException(status_code=404, detail="Session not found")
    _assert_session_owner(session_id, authorization)
    session.reset()
    processor.reset()
    return {"session_id": session_id, "status": "reset"}


def _process_frame(session_id: str, frame):
    session = sessions.get(session_id)
    processor = session_processors.get(session_id)
    if session is None or processor is None:
        raise HTTPException(status_code=404, detail="Session not found")

    start_time = __import__("time").time()
    detector = get_detector()
    pose_result = detector.detect_frame(frame)
    world = extract_world_landmarks(pose_result)
    image = extract_image_landmarks(pose_result)
    processing_time_ms = round((__import__("time").time() - start_time) * 1000.0, 1)

    print(f"[MMX Frame] has_landmarks={'YES' if image else 'NO'} pose_present={'YES' if pose_result.pose_landmarks else 'NO'}")

    if world is None or image is None:
        return _serialize({
            "valid": False,
            "reason": "No landmarks detected",
            "exercise": session._exercise_name(),
            "processing_time_ms": processing_time_ms,
            "landmarks": None,
            "world_landmarks": None,
            "joints": {},
        })

    mmx_result = processor.process(world, image)
    exercise_result = session.update(mmx_result)

    # Format 2D image landmarks for direct canvas overlay
    formatted_landmarks = [
        {
            "x": float(l.x),
            "y": float(l.y),
            "z": float(getattr(l, "z", 0.0)),
            "visibility": float(getattr(l, "visibility", 1.0)),
        }
        for l in image
    ]

    formatted_world = [
        {
            "x": float(l.x),
            "y": float(l.y),
            "z": float(l.z),
            "visibility": float(l.visibility),
        }
        for l in world
    ]

    response = {
        **exercise_result,
        "processing_time_ms": processing_time_ms,
        "landmarks": formatted_landmarks,
        "world_landmarks": formatted_world,
        "joints": mmx_result.get("joints", {}),
        "calibration": mmx_result.get("ankle_calibration"),
    }
    return _serialize(response)


@app.post("/sessions/{session_id}/frame")
async def process_frame(
    session_id: str,
    file: UploadFile = File(...),
    authorization: Optional[str] = Header(default=None),
):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    _assert_session_owner(session_id, authorization)

    data = await file.read(MAX_FRAME_BYTES + 1)
    if not data:
        raise HTTPException(status_code=400, detail="Empty frame")
    if len(data) > MAX_FRAME_BYTES:
        raise HTTPException(status_code=413, detail="Frame payload exceeds 5 MB limit")

    array = __import__("numpy").frombuffer(data, dtype=__import__("numpy").uint8)
    frame = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(status_code=400, detail="Invalid image")

    session_last_active[session_id] = time.monotonic()
    async with _inference_semaphore:
        return await run_in_threadpool(_process_frame, session_id, frame)


@app.post("/sessions/{session_id}/video")
async def process_video(
    session_id: str,
    file: UploadFile = File(...),
):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    suffix = Path(file.filename or "input.mp4").suffix or ".mp4"
    temp_path: Optional[str] = None
    processed = 0
    pose_frames = 0
    valid_frames = 0
    last_result = None

    fd, temp_path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)

    try:
        with open(temp_path, "wb") as out:
            while chunk := await file.read(1024 * 1024):
                out.write(chunk)

        cap = cv2.VideoCapture(temp_path)
        if not cap.isOpened():
            raise HTTPException(status_code=400, detail="Unable to open video")

        detector = MediaPipePoseDetector(MODEL_PATH)
        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break

                processed += 1
                pose_result = detector.detect_frame(frame)
                world = extract_world_landmarks(pose_result)
                image = extract_image_landmarks(pose_result)

                if world is None:
                    continue

                pose_frames += 1
                mmx_result = session_processors[session_id].process(world, image)
                if mmx_result.get("valid"):
                    valid_frames += 1
                last_result = sessions[session_id].update(mmx_result)

        finally:
            detector.close()
            cap.release()

        return _serialize({
            "session_id": session_id,
            "processed_frames": processed,
            "pose_frames": pose_frames,
            "valid_mmx_frames": valid_frames,
            "valid_mmx_rate": (
                (valid_frames / processed * 100.0) if processed else 0.0
            ),
            "final_result": last_result,
            "session_status": sessions[session_id].get_status(),
        })

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.delete("/sessions/{session_id}")
def delete_session(
    session_id: str,
    authorization: Optional[str] = Header(default=None),
):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    _assert_session_owner(session_id, authorization)
    sessions.pop(session_id, None)
    session_processors.pop(session_id, None)
    session_last_active.pop(session_id, None)
    session_owners.pop(session_id, None)
    return {"session_id": session_id, "status": "deleted"}


class SessionReportCreate(BaseModel):
    exercise: str = Field(min_length=1, max_length=64)
    joint: str = Field(min_length=1, max_length=64)
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    duration_seconds: float = Field(default=0.0, ge=0.0, le=86400.0)
    repetitions: int = Field(default=0, ge=0, le=1000)
    rom: float = Field(default=0.0, ge=0.0, le=360.0)
    target_reached: bool = False
    feedback: Optional[str] = Field(default=None, max_length=500)
    session_source: Literal["live_webcam", "synthetic_demo", "legacy"] = "live_webcam"
    idempotency_key: Optional[str] = Field(default=None, max_length=128)
    patient_id: str = Field(default="pt-001", min_length=1, max_length=64)
    pain_level: Optional[int] = Field(default=None, ge=0, le=10)
    stopped_for_pain: bool = False


@app.post("/reports")
def save_session_report(
    report: SessionReportCreate,
    authorization: Optional[str] = Header(default=None),
):
    if report.session_source == "synthetic_demo":
        raise HTTPException(
            status_code=400,
            detail="Synthetic demo sessions cannot be persisted as clinical patient reports.",
        )
    actor = _require_actor(authorization)
    db = Database(DB_PATH)
    try:
        db.initialize()
        try:
            report_id = db.rls_save_session(actor, report.model_dump())
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc))
        saved = db.get_session(report_id)
        response_cache.invalidate_prefix("reports:")
        return _serialize({"id": report_id, "status": "saved", "report": saved})
    finally:
        db.close()


class PrescriptionCreate(BaseModel):
    patient_id: str = Field(min_length=1, max_length=64)
    exercise_id: str = Field(min_length=1, max_length=64)
    target_angle: float = Field(ge=10.0, le=180.0)
    target_reps: int = Field(ge=1, le=50)
    sets: int = Field(ge=1, le=10)
    tempo_seconds: int = Field(ge=1, le=20)
    tolerance: float = Field(default=5.0, ge=1.0, le=30.0)


@app.get("/prescriptions")
def list_prescriptions(
    patient_id: Optional[str] = None,
    authorization: Optional[str] = Header(default=None),
):
    actor = _require_actor(authorization)
    scoped_patient_id = actor.patient_id if actor.role == "patient" else patient_id

    if actor.role != "patient" or not patient_id or patient_id == actor.patient_id:
        cache_key = f"prescriptions:{scoped_patient_id or 'all'}"
        cached = response_cache.get(cache_key)
        if cached is not None:
            return cached

    db = Database(DB_PATH)
    try:
        db.initialize()
        try:
            rows = db.rls_get_prescriptions(actor, requested_patient_id=patient_id)
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc))
        payload = _serialize({"count": len(rows), "prescriptions": rows})
        response_cache.set(f"prescriptions:{scoped_patient_id or 'all'}", payload, ttl_seconds=15.0)
        return payload
    finally:
        db.close()


@app.post("/prescriptions")
def save_prescription(
    prescription: PrescriptionCreate,
    authorization: Optional[str] = Header(default=None),
):
    # Never trust client-supplied x-mmx-role header; enforce verified Bearer token + DB RLS
    actor = _require_actor(authorization)
    db = Database(DB_PATH)
    try:
        db.initialize()
        payload = prescription.model_dump()
        payload["updated_by"] = actor.username
        payload["updated_at"] = datetime.now(timezone.utc).isoformat()
        try:
            pid = db.rls_save_prescription(actor, payload)
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc))
        response_cache.invalidate_prefix("prescriptions:")
        return _serialize({"id": pid, "status": "saved", "prescription": payload})
    finally:
        db.close()


@app.get("/reports")
def list_session_reports(
    patient_id: Optional[str] = None,
    authorization: Optional[str] = Header(default=None),
):
    actor = _require_actor(authorization)
    scoped_patient_id = actor.patient_id if actor.role == "patient" else patient_id

    if actor.role != "patient" or not patient_id or patient_id == actor.patient_id:
        cache_key = f"reports:{scoped_patient_id or 'all'}"
        cached = response_cache.get(cache_key)
        if cached is not None:
            return cached

    db = Database(DB_PATH)
    try:
        db.initialize()
        try:
            rows = db.rls_get_sessions(actor, requested_patient_id=patient_id)
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc))
        payload = _serialize({"count": len(rows), "reports": rows})
        response_cache.set(f"reports:{scoped_patient_id or 'all'}", payload, ttl_seconds=10.0)
        return payload
    finally:
        db.close()


@app.get("/reports/{report_id}")
def get_session_report(
    report_id: int,
    authorization: Optional[str] = Header(default=None),
):
    actor = _require_actor(authorization)
    db = Database(DB_PATH)
    try:
        db.initialize()
        try:
            row = db.rls_get_session(actor, report_id)
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc))
        if row is None:
            raise HTTPException(status_code=404, detail="Report not found")
        return _serialize(row)
    finally:
        db.close()
