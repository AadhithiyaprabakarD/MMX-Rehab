"""
MMX API Security, Rate Limiting & Traffic Congestion Controls

Provides:
- Signed HMAC-SHA256 bearer tokens with expiry
- Thread-safe sliding-window rate limiter per client IP and route bucket
- Thread-safe in-memory TTL response cache with prefix invalidation
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import subprocess
import threading
import time
from collections import deque
from typing import Any, Deque, Dict, Optional, Tuple

from fastapi import HTTPException

from backend.api.email_verify import _load_backend_env

_load_backend_env()
_DEFAULT_SECRET = os.environ.get("MMX_AUTH_SECRET") or secrets.token_hex(32)
TOKEN_ISSUER = "mmx-rehab-api"
TOKEN_AUDIENCE = "mmx-client"


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def create_access_token(user: Dict[str, Any], expires_in_seconds: int = 43200) -> str:
    """Create a signed HMAC-SHA256 bearer token."""
    now = int(time.time())
    header = {"alg": "HS256", "typ": "MMX"}
    payload = {
        "sub": user["username"],
        "uid": user["id"],
        "role": user["role"],
        "patient_id": user.get("patient_id"),
        "full_name": user.get("full_name", user["username"]),
        "iss": TOKEN_ISSUER,
        "aud": TOKEN_AUDIENCE,
        "iat": now,
        "exp": now + expires_in_seconds,
    }
    h_seg = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    p_seg = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{h_seg}.{p_seg}".encode("ascii")
    sig = hmac.new(_DEFAULT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{h_seg}.{p_seg}.{_b64url_encode(sig)}"


def _verify_supabase_token_remote(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify a Supabase Auth JWT against Supabase's /auth/v1/user endpoint and load
    role/patient_id from public.profiles. Uses SSL-capable Python fallback if _ssl
    is unavailable in the host Python build.
    """
    _load_backend_env()
    sb_url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    sb_key = os.environ.get("SUPABASE_PUBLISHABLE_KEY", "").strip()
    if not sb_url or not sb_key:
        return None

    helper = (
        "import json, sys, urllib.request, urllib.error\n"
        "cfg = json.load(sys.stdin)\n"
        "headers = {'apikey': cfg['key'], 'Authorization': 'Bearer ' + cfg['token']}\n"
        "req = urllib.request.Request(cfg['url'] + '/auth/v1/user', headers=headers)\n"
        "try:\n"
        "    with urllib.request.urlopen(req, timeout=8) as r:\n"
        "        user = json.loads(r.read().decode('utf-8'))\n"
        "except urllib.error.HTTPError:\n"
        "    print(json.dumps({'ok': False})); sys.exit(0)\n"
        "uid = user.get('id')\n"
        "email = (user.get('email') or '').lower()\n"
        "prof_url = cfg['url'] + f'/rest/v1/profiles?id=eq.{uid}&select=role,patient_id,full_name'\n"
        "preq = urllib.request.Request(prof_url, headers=headers)\n"
        "profile = {}\n"
        "try:\n"
        "    with urllib.request.urlopen(preq, timeout=8) as pr:\n"
        "        rows = json.loads(pr.read().decode('utf-8'))\n"
        "        if rows:\n"
        "            profile = rows[0]\n"
        "except Exception:\n"
        "    pass\n"
        "role = profile.get('role') if profile.get('role') in ('patient', 'physiotherapist') else 'patient'\n"
        "pid = profile.get('patient_id') or ('pt-' + str(uid).replace('-', '')[:8])\n"
        "fname = profile.get('full_name') or (user.get('user_metadata') or {}).get('full_name') or email\n"
        "print(json.dumps({'ok': True, 'claims': {'sub': email, 'uid': uid, 'role': role, 'patient_id': pid if role == 'patient' else None, 'full_name': fname}}))\n"
    )
    payload = json.dumps({"url": sb_url, "key": sb_key, "token": token})
    try:
        import ssl  # noqa: F401
        import urllib.request
        import urllib.error

        headers = {"apikey": sb_key, "Authorization": f"Bearer {token}"}
        req = urllib.request.Request(f"{sb_url}/auth/v1/user", headers=headers)
        with urllib.request.urlopen(req, timeout=8) as r:
            user = json.loads(r.read().decode("utf-8"))
        uid = user.get("id")
        email = (user.get("email") or "").lower()
        profile = {}
        try:
            preq = urllib.request.Request(
                f"{sb_url}/rest/v1/profiles?id=eq.{uid}&select=role,patient_id,full_name",
                headers=headers,
            )
            with urllib.request.urlopen(preq, timeout=8) as pr:
                rows = json.loads(pr.read().decode("utf-8"))
                if rows:
                    profile = rows[0]
        except Exception:
            pass
        role = profile.get("role") if profile.get("role") in ("patient", "physiotherapist") else "patient"
        pid = profile.get("patient_id") or ("pt-" + str(uid).replace("-", "")[:8])
        fname = profile.get("full_name") or (user.get("user_metadata") or {}).get("full_name") or email
        return {
            "sub": email,
            "uid": uid,
            "role": role,
            "patient_id": pid if role == "patient" else None,
            "full_name": fname,
        }
    except ImportError:
        py315 = r"C:\Users\Aadhi\AppData\Local\Python\pythoncore-3.15-64\python.exe"
        exe = py315 if os.path.exists(py315) else "python"
        proc = subprocess.run([exe, "-c", helper], input=payload, capture_output=True, text=True, timeout=12, check=False)
        if proc.returncode != 0 or not proc.stdout.strip():
            return None
        res = json.loads(proc.stdout.strip())
        return res.get("claims") if res.get("ok") else None
    except Exception:
        return None


_SUPABASE_TOKEN_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}
_SUPABASE_CACHE_LOCK = threading.Lock()


def verify_access_token(token: str) -> Dict[str, Any]:
    """Verify either MMX HMAC token or Supabase Auth JWT; raise 401 on any failure."""
    try:
        parts = token.strip().split(".")
        if len(parts) != 3:
            raise ValueError("Malformed token")
        h_seg, p_seg, s_seg = parts
        header = json.loads(_b64url_decode(h_seg).decode("utf-8"))

        # Path A: Supabase Auth JWT (typ: 'JWT' or non-MMX issuer)
        if header.get("typ") != "MMX":
            tok_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
            now_mono = time.monotonic()
            with _SUPABASE_CACHE_LOCK:
                cached = _SUPABASE_TOKEN_CACHE.get(tok_hash)
                if cached and cached[0] > now_mono:
                    return cached[1]
            claims = _verify_supabase_token_remote(token)
            if not claims:
                raise ValueError("Invalid or expired Supabase token")
            with _SUPABASE_CACHE_LOCK:
                _SUPABASE_TOKEN_CACHE[tok_hash] = (now_mono + 30.0, claims)
            return claims

        # Path B: Local MMX HMAC-SHA256 token
        if header.get("alg") != "HS256":
            raise ValueError("Unsupported token algorithm")
        signing_input = f"{h_seg}.{p_seg}".encode("ascii")
        expected_sig = hmac.new(
            _DEFAULT_SECRET.encode("utf-8"),
            signing_input,
            hashlib.sha256,
        ).digest()
        actual_sig = _b64url_decode(s_seg)
        if not hmac.compare_digest(expected_sig, actual_sig):
            raise ValueError("Invalid token signature")
        payload = json.loads(_b64url_decode(p_seg).decode("utf-8"))
        if payload.get("iss") != TOKEN_ISSUER or payload.get("aud") != TOKEN_AUDIENCE:
            raise ValueError("Invalid token issuer or audience")
        if int(payload.get("exp", 0)) < int(time.time()):
            raise ValueError("Token expired")
        if not payload.get("sub") or payload.get("role") not in ("patient", "physiotherapist"):
            raise ValueError("Invalid token claims")
        return payload
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def extract_bearer_token(authorization: Optional[str]) -> Optional[str]:
    if not authorization or not isinstance(authorization, str):
        return None
    parts = authorization.strip().split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Authorization header must use Bearer scheme",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return parts[1].strip()


class SlidingWindowRateLimiter:
    """Thread-safe sliding-window rate limiter supporting Per-IP, Per-User, and brute-force lockout."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._buckets: Dict[Tuple[str, str], Deque[float]] = {}
        self._failed_logins: Dict[str, Tuple[int, float]] = {}

    def check(self, client_key: str, bucket: str, limit: int, window_seconds: float) -> Tuple[bool, int]:
        now = time.monotonic()
        cutoff = now - window_seconds
        key = (client_key, bucket)
        with self._lock:
            dq = self._buckets.get(key)
            if dq is None:
                dq = deque()
                self._buckets[key] = dq
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= limit:
                retry_after = max(1, int(window_seconds - (now - dq[0])) + 1)
                return False, retry_after
            dq.append(now)
            return True, 0

    def check_dual(
        self,
        ip_key: str,
        user_key: Optional[str],
        bucket: str,
        ip_limit: int,
        user_limit: int,
        window_seconds: float,
    ) -> Tuple[bool, int]:
        ok_ip, retry_ip = self.check(f"ip:{ip_key}", bucket, ip_limit, window_seconds)
        if not ok_ip:
            return False, retry_ip
        if user_key:
            ok_user, retry_user = self.check(f"user:{user_key}", bucket, user_limit, window_seconds)
            if not ok_user:
                return False, retry_user
        return True, 0

    def is_login_locked(self, username: str) -> Tuple[bool, int]:
        key = username.strip().lower()
        now = time.monotonic()
        with self._lock:
            entry = self._failed_logins.get(key)
            if not entry:
                return False, 0
            _, locked_until = entry
            if locked_until > now:
                return True, max(1, int(locked_until - now) + 1)
            return False, 0

    def record_login_failure(
        self,
        username: str,
        max_attempts: int = 5,
        lockout_seconds: float = 120.0,
    ) -> Tuple[bool, int]:
        key = username.strip().lower()
        now = time.monotonic()
        with self._lock:
            count, locked_until = self._failed_logins.get(key, (0, 0.0))
            if locked_until > now:
                return True, max(1, int(locked_until - now) + 1)
            count += 1
            if count >= max_attempts:
                new_until = now + lockout_seconds
                self._failed_logins[key] = (count, new_until)
                return True, int(lockout_seconds)
            self._failed_logins[key] = (count, 0.0)
            return False, 0

    def clear_login_failures(self, username: str) -> None:
        key = username.strip().lower()
        with self._lock:
            self._failed_logins.pop(key, None)


class TTLCache:
    """Thread-safe in-memory TTL cache to reduce SQLite read congestion under multi-user load."""

    def __init__(self, max_entries: int = 256) -> None:
        self._lock = threading.Lock()
        self._store: Dict[str, Tuple[float, Any]] = {}
        self._max_entries = max_entries

    def get(self, key: str) -> Optional[Any]:
        now = time.monotonic()
        with self._lock:
            item = self._store.get(key)
            if item is None:
                return None
            expires_at, value = item
            if now > expires_at:
                self._store.pop(key, None)
                return None
            return value

    def set(self, key: str, value: Any, ttl_seconds: float) -> None:
        now = time.monotonic()
        with self._lock:
            if len(self._store) >= self._max_entries:
                expired = [k for k, (exp, _) in self._store.items() if now > exp]
                for k in expired:
                    self._store.pop(k, None)
                if len(self._store) >= self._max_entries:
                    self._store.clear()
            self._store[key] = (now + ttl_seconds, value)

    def invalidate_prefix(self, prefix: str) -> None:
        with self._lock:
            keys = [k for k in self._store if k.startswith(prefix)]
            for k in keys:
                self._store.pop(k, None)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()
