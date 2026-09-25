"""
Final MMX rehabilitation API.

Application layer around the already-tested MMX processing pipeline.
Raw uploaded videos are processed from a temporary file and removed
after processing.
"""

from __future__ import annotations

import base64
import os
import tempfile
import uuid
from pathlib import Path
from typing import Dict, Optional

import cv2
from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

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

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "pose_landmarker" / "pose_landmarker_full.task"

app = FastAPI(
    title="MMX Rehabilitation API",
    version="1.0.0",
    description="Camera-based AI rehabilitation movement analysis.",
)

sessions: Dict[str, ExerciseSession] = {}
session_processors: Dict[str, MMXProcessor] = {}


class SessionCreate(BaseModel):
    exercise: str
    measurement_mode: str = "3d"
    min_visibility: float = 0.60
    alpha: float = 0.1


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
    return {
        "status": "ok",
        "model_exists": MODEL_PATH.exists(),
        "active_sessions": len(sessions),
    }


@app.get("/exercises")
def exercises():
    return {
        "single_joint": list_exercises(),
        "multi_joint": sorted(MULTI_JOINT_EXERCISES.keys()),
    }


@app.post("/sessions")
def create_session(request: SessionCreate):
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

    return {
        "session_id": session_id,
        "exercise": request.exercise,
        "status": "created",
    }


@app.get("/sessions/{session_id}")
def get_session(session_id: str):
    session = sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return _serialize(session.get_status())


@app.post("/sessions/{session_id}/reset")
def reset_session(session_id: str):
    session = sessions.get(session_id)
    processor = session_processors.get(session_id)
    if session is None or processor is None:
        raise HTTPException(status_code=404, detail="Session not found")
    session.reset()
    processor.reset()
    return {"session_id": session_id, "status": "reset"}


def _process_frame(session_id: str, frame):
    session = sessions.get(session_id)
    processor = session_processors.get(session_id)
    if session is None or processor is None:
        raise HTTPException(status_code=404, detail="Session not found")

    detector = MediaPipePoseDetector(MODEL_PATH)
    try:
        pose_result = detector.detect_frame(frame)
        world = extract_world_landmarks(pose_result)
        image = extract_image_landmarks(pose_result)

        if world is None:
            return {
                "valid": False,
                "reason": "No landmarks detected",
                "exercise": session._exercise_name(),
            }

        mmx_result = processor.process(world, image)
        exercise_result = session.update(mmx_result)
        return _serialize(exercise_result)
    finally:
        detector.close()


@app.post("/sessions/{session_id}/frame")
async def process_frame(
    session_id: str,
    file: UploadFile = File(...),
):
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty frame")

    array = __import__("numpy").frombuffer(data, dtype=__import__("numpy").uint8)
    frame = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(status_code=400, detail="Invalid image")

    return _process_frame(session_id, frame)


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
def delete_session(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    sessions.pop(session_id, None)
    session_processors.pop(session_id, None)
    return {"session_id": session_id, "status": "deleted"}
