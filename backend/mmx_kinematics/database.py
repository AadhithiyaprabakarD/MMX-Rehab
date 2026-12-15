"""
MMX SQLite Database

Stores completed rehabilitation sessions.

The database layer is intentionally independent of:
- MediaPipe
- joint kinematics
- exercise analysis
- frontend code
"""

import hashlib
import hmac
import secrets
import sqlite3
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class ActorContext:
    """Verified server-side security principal for database Row-Level Security (RLS)."""
    username: str
    role: str
    patient_id: str | None = None


class Database:

    def __init__(self, database_path):
        """
        Parameters
        ----------
        database_path : str or Path
            SQLite database location.

            Use ":memory:" for tests.
        """

        self.database_path = str(
            database_path
        )

        self.connection = None

    # ========================================================
    # CONNECT
    # ========================================================

    def _connect(self):
        """
        Open the SQLite connection if necessary.
        """

        if self.connection is None:

            if self.database_path != ":memory:":

                path = Path(
                    self.database_path
                )

                path.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

            self.connection = sqlite3.connect(
                self.database_path
            )

            self.connection.row_factory = (
                sqlite3.Row
            )
            self.connection.execute("PRAGMA busy_timeout = 5000")
            if self.database_path != ":memory:":
                self.connection.execute("PRAGMA journal_mode = WAL")

        return self.connection

    # ========================================================
    # INITIALIZE
    # ========================================================

    def initialize(self):
        """
        Create the sessions table if it does not exist.
        """

        connection = self._connect()

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                exercise TEXT NOT NULL,

                joint TEXT NOT NULL,

                start_time TEXT,

                end_time TEXT,

                duration_seconds REAL NOT NULL DEFAULT 0.0,

                repetitions INTEGER NOT NULL DEFAULT 0,

                rom REAL NOT NULL DEFAULT 0.0,

                target_reached INTEGER NOT NULL DEFAULT 0,

                feedback TEXT,

                session_source TEXT NOT NULL DEFAULT 'legacy',

                idempotency_key TEXT,

                patient_id TEXT NOT NULL DEFAULT 'pt-001',

                pain_level INTEGER,

                stopped_for_pain INTEGER NOT NULL DEFAULT 0

            )
            """
        )

        cols = [
            row["name"]
            for row in connection.execute("PRAGMA table_info(sessions)").fetchall()
        ]
        if "session_source" not in cols:
            connection.execute(
                "ALTER TABLE sessions ADD COLUMN session_source TEXT NOT NULL DEFAULT 'legacy'"
            )
        if "idempotency_key" not in cols:
            connection.execute(
                "ALTER TABLE sessions ADD COLUMN idempotency_key TEXT"
            )
        if "patient_id" not in cols:
            connection.execute(
                "ALTER TABLE sessions ADD COLUMN patient_id TEXT NOT NULL DEFAULT 'pt-001'"
            )
        if "pain_level" not in cols:
            connection.execute(
                "ALTER TABLE sessions ADD COLUMN pain_level INTEGER"
            )
        if "stopped_for_pain" not in cols:
            connection.execute(
                "ALTER TABLE sessions ADD COLUMN stopped_for_pain INTEGER NOT NULL DEFAULT 0"
            )

        connection.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_sessions_idempotency
            ON sessions(idempotency_key)
            WHERE idempotency_key IS NOT NULL
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS prescriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT NOT NULL,
                exercise_id TEXT NOT NULL,
                target_angle REAL NOT NULL,
                target_reps INTEGER NOT NULL,
                sets INTEGER NOT NULL,
                tempo_seconds INTEGER NOT NULL,
                tolerance REAL NOT NULL DEFAULT 5.0,
                updated_by TEXT NOT NULL DEFAULT 'physiotherapist',
                updated_at TEXT NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('patient', 'physiotherapist')),
                patient_id TEXT,
                password_hash TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            )
            """
        )

        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_sessions_patient_id ON sessions(patient_id)"
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_prescriptions_patient_id ON prescriptions(patient_id)"
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_patient_id ON users(patient_id)"
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS security_audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                actor_username TEXT,
                actor_role TEXT,
                target_patient_id TEXT,
                detail TEXT,
                created_at TEXT NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS email_verifications (
                email TEXT PRIMARY KEY,
                code_hash TEXT NOT NULL,
                expires_at INTEGER NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0,
                verified INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )

        connection.commit()
        self.seed_default_users()

    # ========================================================
    # SAVE SESSION
    # ========================================================

    def save_session(
        self,
        session
    ):
        """
        Save one completed session.

        Returns
        -------
        int
            Newly created session ID.
        """

        connection = self._connect()
        idem_key = session.get("idempotency_key")
        if idem_key:
            existing = connection.execute(
                "SELECT id FROM sessions WHERE idempotency_key = ?",
                (idem_key,),
            ).fetchone()
            if existing is not None:
                return int(existing["id"])

        with connection:
            cursor = connection.execute(
                """
                INSERT INTO sessions (

                    exercise,
                    joint,
                    start_time,
                    end_time,
                    duration_seconds,
                    repetitions,
                    rom,
                    target_reached,
                    feedback,
                    session_source,
                    idempotency_key,
                    patient_id,
                    pain_level,
                    stopped_for_pain

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session["exercise"],
                    session["joint"],
                    session.get("start_time"),
                    session.get("end_time"),
                    float(
                        session.get(
                            "duration_seconds",
                            0.0
                        )
                    ),
                    int(
                        session.get(
                            "repetitions",
                            0
                        )
                    ),
                    float(
                        session.get(
                            "rom",
                            0.0
                        )
                    ),
                    int(
                        bool(
                            session.get(
                                "target_reached",
                                False
                            )
                        )
                    ),
                    session.get("feedback"),
                    session.get("session_source", "live_webcam"),
                    idem_key,
                    session.get("patient_id", "pt-001"),
                    session.get("pain_level"),
                    int(bool(session.get("stopped_for_pain", False))),
                )
            )

        return cursor.lastrowid

    # ========================================================
    # GET ONE SESSION
    # ========================================================

    def get_session(
        self,
        session_id
    ):
        """
        Retrieve one session by ID.
        """

        connection = self._connect()

        cursor = connection.execute(
            """
            SELECT
                id,
                exercise,
                joint,
                start_time,
                end_time,
                duration_seconds,
                repetitions,
                rom,
                target_reached,
                feedback,
                session_source,
                idempotency_key,
                patient_id,
                pain_level,
                stopped_for_pain

            FROM sessions

            WHERE id = ?
            """,
            (
                int(session_id),
            )
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return self._row_to_dict(
            row
        )

    # ========================================================
    # GET ALL SESSIONS
    # ========================================================

    def get_sessions(self, patient_id=None):
        """
        Retrieve stored sessions, optionally scoped to a patient_id.

        Returns newest sessions first.
        """

        connection = self._connect()

        if patient_id:
            cursor = connection.execute(
                """
                SELECT
                    id,
                    exercise,
                    joint,
                    start_time,
                    end_time,
                    duration_seconds,
                    repetitions,
                    rom,
                    target_reached,
                    feedback,
                    session_source,
                    idempotency_key,
                    patient_id,
                    pain_level,
                    stopped_for_pain

                FROM sessions

                WHERE patient_id = ?
                ORDER BY id DESC
                """,
                (patient_id,),
            )
        else:
            cursor = connection.execute(
                """
                SELECT
                    id,
                    exercise,
                    joint,
                    start_time,
                    end_time,
                    duration_seconds,
                    repetitions,
                    rom,
                    target_reached,
                    feedback,
                    session_source,
                    idempotency_key,
                    patient_id,
                    pain_level,
                    stopped_for_pain

                FROM sessions

                ORDER BY id DESC
                """
            )

        rows = cursor.fetchall()

        return [
            self._row_to_dict(row)
            for row in rows
        ]

    # ========================================================
    # DELETE SESSION
    # ========================================================

    def delete_session(
        self,
        session_id
    ):
        """
        Delete a session.

        Returns
        -------
        bool
            True if a session was deleted.
        """

        connection = self._connect()

        cursor = connection.execute(
            """
            DELETE FROM sessions
            WHERE id = ?
            """,
            (
                int(session_id),
            )
        )

        connection.commit()

        return (
            cursor.rowcount > 0
        )

    # ========================================================
    # ROW CONVERSION
    # ========================================================

    def save_prescription(self, prescription):
        connection = self._connect()
        with connection:
            cursor = connection.execute(
                """
                INSERT INTO prescriptions (
                    patient_id,
                    exercise_id,
                    target_angle,
                    target_reps,
                    sets,
                    tempo_seconds,
                    tolerance,
                    updated_by,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    prescription["patient_id"],
                    prescription["exercise_id"],
                    float(prescription["target_angle"]),
                    int(prescription["target_reps"]),
                    int(prescription["sets"]),
                    int(prescription["tempo_seconds"]),
                    float(prescription.get("tolerance", 5.0)),
                    prescription.get("updated_by", "physiotherapist"),
                    prescription["updated_at"],
                ),
            )
        return cursor.lastrowid

    def get_prescriptions(self, patient_id=None):
        connection = self._connect()
        if patient_id:
            cursor = connection.execute(
                "SELECT * FROM prescriptions WHERE patient_id = ? ORDER BY id DESC",
                (patient_id,),
            )
        else:
            cursor = connection.execute(
                "SELECT * FROM prescriptions ORDER BY id DESC"
            )
        return [dict(r) for r in cursor.fetchall()]

    # ========================================================
    # USERS & AUTHENTICATION
    # ========================================================

    @staticmethod
    def _derive_key(password: str, salt: str, iterations: int) -> str:
        pw_bytes = password.encode("utf-8")
        salt_bytes = salt.encode("utf-8")
        if hasattr(hashlib, "pbkdf2_hmac"):
            return hashlib.pbkdf2_hmac("sha256", pw_bytes, salt_bytes, iterations).hex()
        # Fallback iterated HMAC-SHA256 key stretching for minimal Python builds
        digest = hmac.new(salt_bytes, pw_bytes, hashlib.sha256).digest()
        for _ in range(min(iterations, 20_000)):
            digest = hmac.new(pw_bytes, digest + salt_bytes, hashlib.sha256).digest()
        return digest.hex()

    @classmethod
    def hash_password(cls, password: str) -> str:
        salt = secrets.token_hex(16)
        iterations = 120_000 if hasattr(hashlib, "pbkdf2_hmac") else 10_000
        dk_hex = cls._derive_key(password, salt, iterations)
        return f"pbkdf2_sha256${iterations}${salt}${dk_hex}"

    @classmethod
    def verify_password(cls, password: str, stored_hash: str) -> bool:
        try:
            algo, iter_str, salt, expected_hex = stored_hash.split("$", 3)
            if algo != "pbkdf2_sha256":
                return False
            actual_hex = cls._derive_key(password, salt, int(iter_str))
            return hmac.compare_digest(actual_hex, expected_hex)
        except Exception:
            return False

    @staticmethod
    def _sanitize_user(row) -> dict:
        data = dict(row)
        data.pop("password_hash", None)
        data["is_active"] = bool(data.get("is_active", 1))
        return data

    def _next_patient_id(self) -> str:
        connection = self._connect()
        rows = connection.execute(
            "SELECT patient_id FROM users WHERE patient_id IS NOT NULL"
        ).fetchall()
        max_num = 0
        for r in rows:
            pid = str(r["patient_id"] or "")
            if pid.startswith("pt-"):
                try:
                    max_num = max(max_num, int(pid.split("-", 1)[1]))
                except ValueError:
                    pass
        return f"pt-{max_num + 1:03d}"

    def create_user(
        self,
        username: str,
        full_name: str,
        role: str,
        password: str,
        patient_id: str | None = None,
    ) -> dict:
        connection = self._connect()
        norm_username = username.strip().lower()
        norm_role = role.strip().lower()
        if norm_role not in ("patient", "physiotherapist"):
            raise ValueError("Role must be 'patient' or 'physiotherapist'")

        existing = connection.execute(
            "SELECT id FROM users WHERE username = ?",
            (norm_username,),
        ).fetchone()
        if existing is not None:
            raise ValueError("Username already registered")

        assigned_patient_id = None
        if norm_role == "patient":
            assigned_patient_id = (patient_id or "").strip() or self._next_patient_id()

        created_at = datetime.now(timezone.utc).isoformat()
        password_hash = self.hash_password(password)

        with connection:
            cursor = connection.execute(
                """
                INSERT INTO users (
                    username, full_name, role, patient_id, password_hash, is_active, created_at
                ) VALUES (?, ?, ?, ?, ?, 1, ?)
                """,
                (
                    norm_username,
                    full_name.strip(),
                    norm_role,
                    assigned_patient_id,
                    password_hash,
                    created_at,
                ),
            )
        row = connection.execute(
            "SELECT * FROM users WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()
        return self._sanitize_user(row)

    def authenticate_user(self, username: str, password: str) -> dict | None:
        connection = self._connect()
        norm_username = username.strip().lower()
        row = connection.execute(
            "SELECT * FROM users WHERE username = ? AND is_active = 1",
            (norm_username,),
        ).fetchone()
        if row is None:
            return None
        if not self.verify_password(password, row["password_hash"]):
            return None
        return self._sanitize_user(row)

    def get_user_by_username(self, username: str) -> dict | None:
        connection = self._connect()
        row = connection.execute(
            "SELECT * FROM users WHERE username = ? AND is_active = 1",
            (username.strip().lower(),),
        ).fetchone()
        if row is None:
            return None
        return self._sanitize_user(row)

    def list_patients(self) -> list[dict]:
        connection = self._connect()
        rows = connection.execute(
            """
            SELECT id, username, full_name, role, patient_id, is_active, created_at
            FROM users
            WHERE role = 'patient' AND is_active = 1
            ORDER BY id ASC
            """
        ).fetchall()
        return [self._sanitize_user(r) for r in rows]

    def seed_default_users(self):
        defaults = [
            ("sarah@mmx.health", "Sarah Chen", "patient", "pt-001", "patient123"),
            ("marcus@mmx.health", "Marcus Vance", "patient", "pt-002", "patient123"),
            ("elena@mmx.health", "Elena Rostova", "patient", "pt-003", "patient123"),
            ("aris@mmx.health", "Dr. Aris Thorne, PT", "physiotherapist", None, "physio123"),
        ]
        connection = self._connect()
        for username, full_name, role, pid, pw in defaults:
            exists = connection.execute(
                "SELECT id FROM users WHERE username = ?",
                (username,),
            ).fetchone()
            if exists is None:
                self.create_user(
                    username=username,
                    full_name=full_name,
                    role=role,
                    password=pw,
                    patient_id=pid,
                )

    # ========================================================
    # ROW-LEVEL SECURITY (RLS) DATA ACCESS LAYER
    # ========================================================

    def log_security_event(
        self,
        event_type: str,
        actor_username: str | None = None,
        actor_role: str | None = None,
        target_patient_id: str | None = None,
        detail: str | None = None,
    ) -> None:
        connection = self._connect()
        with connection:
            connection.execute(
                """
                INSERT INTO security_audit_logs (
                    event_type, actor_username, actor_role, target_patient_id, detail, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    event_type,
                    actor_username,
                    actor_role,
                    target_patient_id,
                    detail,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

    @staticmethod
    def _assert_rls_actor(actor: ActorContext | None) -> ActorContext:
        if actor is None or not actor.username or actor.role not in ("patient", "physiotherapist"):
            raise PermissionError("RLS denial: valid authenticated actor required.")
        if actor.role == "patient" and not actor.patient_id:
            raise PermissionError("RLS denial: patient actor missing patient_id scope.")
        return actor

    def rls_get_sessions(self, actor: ActorContext, requested_patient_id: str | None = None) -> list[dict]:
        actor = self._assert_rls_actor(actor)
        if actor.role == "patient":
            if requested_patient_id and requested_patient_id != actor.patient_id:
                self.log_security_event(
                    "RLS_DENIED_READ_SESSIONS",
                    actor.username,
                    actor.role,
                    requested_patient_id,
                    "Cross-patient session read blocked",
                )
                raise PermissionError("RLS denial: patients may only access their own sessions.")
            return self.get_sessions(patient_id=actor.patient_id)
        return self.get_sessions(patient_id=requested_patient_id)

    def rls_get_session(self, actor: ActorContext, session_id: int) -> dict | None:
        actor = self._assert_rls_actor(actor)
        row = self.get_session(session_id)
        if row is None:
            return None
        if actor.role == "patient" and row.get("patient_id") != actor.patient_id:
            self.log_security_event(
                "RLS_DENIED_READ_SESSION",
                actor.username,
                actor.role,
                str(row.get("patient_id")),
                f"Blocked access to session {session_id}",
            )
            raise PermissionError("RLS denial: cannot access another patient's session report.")
        return row

    def rls_save_session(self, actor: ActorContext, session: dict) -> int:
        actor = self._assert_rls_actor(actor)
        payload = dict(session)
        if actor.role == "patient":
            req_pid = payload.get("patient_id")
            if req_pid and req_pid != actor.patient_id:
                self.log_security_event(
                    "RLS_DENIED_WRITE_SESSION",
                    actor.username,
                    actor.role,
                    str(req_pid),
                    "Cross-patient session write blocked",
                )
                raise PermissionError("RLS denial: patients may only save sessions for their own patient_id.")
            payload["patient_id"] = actor.patient_id
        return self.save_session(payload)

    def rls_get_prescriptions(self, actor: ActorContext, requested_patient_id: str | None = None) -> list[dict]:
        actor = self._assert_rls_actor(actor)
        if actor.role == "patient":
            if requested_patient_id and requested_patient_id != actor.patient_id:
                self.log_security_event(
                    "RLS_DENIED_READ_PRESCRIPTIONS",
                    actor.username,
                    actor.role,
                    requested_patient_id,
                    "Cross-patient prescription read blocked",
                )
                raise PermissionError("RLS denial: patients may only view their own prescriptions.")
            return self.get_prescriptions(patient_id=actor.patient_id)
        return self.get_prescriptions(patient_id=requested_patient_id)

    def rls_save_prescription(self, actor: ActorContext, prescription: dict) -> int:
        actor = self._assert_rls_actor(actor)
        if actor.role != "physiotherapist":
            self.log_security_event(
                "RLS_DENIED_WRITE_PRESCRIPTION",
                actor.username,
                actor.role,
                str(prescription.get("patient_id")),
                "Non-physiotherapist prescription write blocked",
            )
            raise PermissionError("RLS denial: only physiotherapists may modify prescriptions.")
        return self.save_prescription(prescription)

    def rls_list_patients(self, actor: ActorContext) -> list[dict]:
        actor = self._assert_rls_actor(actor)
        if actor.role != "physiotherapist":
            self.log_security_event(
                "RLS_DENIED_LIST_PATIENTS",
                actor.username,
                actor.role,
                None,
                "Non-physiotherapist patient roster read blocked",
            )
            raise PermissionError("RLS denial: only physiotherapists may view the patient roster.")
        return self.list_patients()

    # ========================================================
    # EMAIL OTP VERIFICATION
    # ========================================================

    def create_email_verification(self, email: str, ttl_seconds: int = 600) -> str:
        norm_email = email.strip().lower()
        code = f"{secrets.randbelow(1_000_000):06d}"
        code_hash = self.hash_password(code)
        expires_at = int(time.time()) + ttl_seconds
        created_at = datetime.now(timezone.utc).isoformat()
        connection = self._connect()
        with connection:
            connection.execute(
                """
                INSERT INTO email_verifications (email, code_hash, expires_at, attempts, verified, created_at)
                VALUES (?, ?, ?, 0, 0, ?)
                ON CONFLICT(email) DO UPDATE SET
                    code_hash = excluded.code_hash,
                    expires_at = excluded.expires_at,
                    attempts = 0,
                    verified = 0,
                    created_at = excluded.created_at
                """,
                (norm_email, code_hash, expires_at, created_at),
            )
        return code

    def verify_email_code(self, email: str, code: str) -> None:
        norm_email = email.strip().lower()
        clean_code = code.strip()
        connection = self._connect()
        row = connection.execute(
            "SELECT * FROM email_verifications WHERE email = ?",
            (norm_email,),
        ).fetchone()
        if row is None:
            raise ValueError("Please request an email verification code first.")
        if int(row["expires_at"]) < int(time.time()):
            raise ValueError("Verification code expired. Please request a new code.")
        if int(row["attempts"]) >= 5:
            raise ValueError("Too many invalid verification attempts. Please request a new code.")

        if not self.verify_password(clean_code, row["code_hash"]):
            with connection:
                connection.execute(
                    "UPDATE email_verifications SET attempts = attempts + 1 WHERE email = ?",
                    (norm_email,),
                )
            raise ValueError("Invalid email verification code.")

        with connection:
            connection.execute(
                "DELETE FROM email_verifications WHERE email = ?",
                (norm_email,),
            )

    @staticmethod
    def _row_to_dict(
        row
    ):
        """
        Convert SQLite row into a normal Python dictionary.
        """

        result = dict(row)

        result["target_reached"] = bool(
            result["target_reached"]
        )
        if "stopped_for_pain" in result:
            result["stopped_for_pain"] = bool(result["stopped_for_pain"])

        return result

    # ========================================================
    # CLOSE
    # ========================================================

    def close(self):
        """
        Close the database connection.
        """

        if self.connection is not None:

            self.connection.close()

            self.connection = None