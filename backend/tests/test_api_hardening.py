import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi import HTTPException
from pydantic import ValidationError

from backend.api import main as api_main


class TestAPIHardening(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.orig_db_path = api_main.DB_PATH
        api_main.DB_PATH = Path(self.temp_dir.name) / "test_mmx.db"
        api_main.response_cache.clear()
        api_main.rate_limiter._failed_logins.clear()
        db = api_main.Database(api_main.DB_PATH)
        db.initialize()
        db.close()

    def _auth_header(self, username: str, password: str) -> str:
        res = api_main.login(api_main.LoginRequest(username=username, password=password))
        return f"Bearer {res['access_token']}"

    def tearDown(self):
        api_main.DB_PATH = self.orig_db_path
        self.temp_dir.cleanup()

    def test_health_and_exercises(self):
        h = api_main.health()
        self.assertEqual(h["status"], "ok")

        ex = api_main.exercises()
        self.assertIn("squat", ex["single_joint"])

    def test_squat_session_creation_and_validation(self):
        req = api_main.SessionCreate(exercise="squat", measurement_mode="3d")
        res = api_main.create_session(req)
        sid = res["session_id"]
        self.assertIn(sid, api_main.sessions)

        with self.assertRaises(ValidationError):
            api_main.SessionCreate(exercise="squat", measurement_mode="invalid")

        api_main.delete_session(sid)

    def test_reports_demo_rejection_idempotency_and_pain_flag(self):
        demo_req = api_main.SessionReportCreate(
            exercise="knee_flexion",
            joint="right_knee",
            duration_seconds=10,
            repetitions=3,
            rom=100.0,
            target_reached=True,
            session_source="synthetic_demo",
        )
        with self.assertRaises(HTTPException) as ctx:
            api_main.save_session_report(demo_req)
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(ValidationError):
            api_main.SessionReportCreate(
                exercise="knee_flexion",
                joint="right_knee",
                duration_seconds=-5.0,
                repetitions=1,
                rom=90.0,
                target_reached=True,
            )

        payload = api_main.SessionReportCreate(
            exercise="knee_flexion",
            joint="right_knee",
            duration_seconds=25.0,
            repetitions=5,
            rom=112.5,
            target_reached=True,
            session_source="live_webcam",
            idempotency_key="idem-test-001",
            stopped_for_pain=True,
            pain_level=4,
        )
        sarah_token = self._auth_header("sarah@mmx.health", "patient123")
        r1 = api_main.save_session_report(payload, authorization=sarah_token)
        r2 = api_main.save_session_report(payload, authorization=sarah_token)
        self.assertEqual(r1["id"], r2["id"])

        # Unauthenticated /reports read must be rejected with 401
        with self.assertRaises(HTTPException) as unauth_read:
            api_main.list_session_reports(authorization=None)
        self.assertEqual(unauth_read.exception.status_code, 401)

        listed = api_main.list_session_reports(authorization=sarah_token)
        self.assertEqual(listed["count"], 1)
        self.assertTrue(listed["reports"][0]["stopped_for_pain"])
        self.assertEqual(listed["reports"][0]["pain_level"], 4)

    def test_prescriptions_rbac_and_persistence(self):
        sarah_token = self._auth_header("sarah@mmx.health", "patient123")
        aris_token = self._auth_header("aris@mmx.health", "physio123")
        rx_body = api_main.PrescriptionCreate(
            patient_id="pt-001",
            exercise_id="knee_flexion",
            target_angle=120.0,
            target_reps=12,
            sets=3,
            tempo_seconds=4,
        )
        # Unauthenticated prescription write must return 401
        with self.assertRaises(HTTPException) as unauth_rx:
            api_main.save_prescription(rx_body, authorization=None)
        self.assertEqual(unauth_rx.exception.status_code, 401)

        # Patient token cannot write prescriptions (403)
        with self.assertRaises(HTTPException) as ctx:
            api_main.save_prescription(rx_body, authorization=sarah_token)
        self.assertEqual(ctx.exception.status_code, 403)

        ok = api_main.save_prescription(rx_body, authorization=aris_token)
        self.assertEqual(ok["status"], "saved")

        fetched = api_main.list_prescriptions(patient_id="pt-001", authorization=sarah_token)
        self.assertEqual(fetched["count"], 1)
        self.assertEqual(fetched["prescriptions"][0]["target_angle"], 120.0)

    def test_multi_user_auth_isolation_and_cache(self):
        # Non-existing email domain must be rejected by DNS MX check
        with self.assertRaises(HTTPException) as bad_mx:
            api_main.request_email_verification(
                api_main.VerificationRequest(username="fake@nonexistentdomain987654321.xyz")
            )
        self.assertEqual(bad_mx.exception.status_code, 400)

        # Disposable email domain must be rejected
        with self.assertRaises(HTTPException) as disp_ctx:
            api_main.request_email_verification(
                api_main.VerificationRequest(username="spammer@mailinator.com")
            )
        self.assertEqual(disp_ctx.exception.status_code, 400)

        # Request verification for a valid MX domain (gmail.com) using mocked SMTP sender
        captured_codes = {}

        def fake_send_email(to_email: str, code: str):
            captured_codes[to_email] = code
            return {"delivered": True, "mode": "smtp"}

        with patch.object(api_main, "send_verification_email", side_effect=fake_send_email):
            ver = api_main.request_email_verification(
                api_main.VerificationRequest(username="alex.rivera@gmail.com")
            )
        self.assertEqual(ver["status"], "verification_sent")
        self.assertNotIn("dev_code", ver)
        code = captured_codes["alex.rivera@gmail.com"]

        # Wrong verification code must be rejected with 400
        with self.assertRaises(HTTPException) as wrong_otp:
            api_main.register(
                api_main.RegisterRequest(
                    username="alex.rivera@gmail.com",
                    full_name="Alex Rivera",
                    password="securepass123",
                    verification_code="000000",
                    role="patient",
                )
            )
        self.assertEqual(wrong_otp.exception.status_code, 400)

        # Register a new patient with valid OTP (should auto-assign pt-004 after seeded pt-001..003)
        reg = api_main.register(
            api_main.RegisterRequest(
                username="alex.rivera@gmail.com",
                full_name="Alex Rivera",
                password="securepass123",
                verification_code=code,
                role="patient",
            )
        )
        self.assertEqual(reg["user"]["role"], "patient")
        self.assertTrue(reg["user"]["patient_id"].startswith("pt-"))
        self.assertNotIn("password_hash", reg["user"])
        alex_token = f"Bearer {reg['access_token']}"

        # Duplicate registration rejected with 409
        with self.assertRaises(HTTPException) as dup_ctx:
            api_main.request_email_verification(
                api_main.VerificationRequest(username="alex.rivera@gmail.com")
            )
        self.assertEqual(dup_ctx.exception.status_code, 409)

        # Login seeded patient Sarah (pt-001) & physio Dr. Aris
        sarah_login = api_main.login(
            api_main.LoginRequest(username="sarah@mmx.health", password="patient123")
        )
        sarah_token = f"Bearer {sarah_login['access_token']}"

        aris_login = api_main.login(
            api_main.LoginRequest(username="aris@mmx.health", password="physio123")
        )
        aris_token = f"Bearer {aris_login['access_token']}"

        # Wrong password rejected with 401
        with self.assertRaises(HTTPException) as bad_pw:
            api_main.login(api_main.LoginRequest(username="sarah@mmx.health", password="wrongpassword"))
        self.assertEqual(bad_pw.exception.status_code, 401)

        # Tampered token rejected with 401
        with self.assertRaises(HTTPException) as bad_tok:
            api_main.auth_me(authorization=sarah_token + "tampered")
        self.assertEqual(bad_tok.exception.status_code, 401)

        # Patient isolation: Alex cannot save or read Sarah's (pt-001) reports
        with self.assertRaises(HTTPException) as cross_write:
            api_main.save_session_report(
                api_main.SessionReportCreate(
                    exercise="knee_flexion",
                    joint="right_knee",
                    duration_seconds=30.0,
                    repetitions=8,
                    rom=115.0,
                    target_reached=True,
                    patient_id="pt-001",
                ),
                authorization=alex_token,
            )
        self.assertEqual(cross_write.exception.status_code, 403)

        with self.assertRaises(HTTPException) as cross_read:
            api_main.list_session_reports(patient_id="pt-001", authorization=alex_token)
        self.assertEqual(cross_read.exception.status_code, 403)

        # Patient cannot view full roster (/patients)
        with self.assertRaises(HTTPException) as roster_deny:
            api_main.list_patients(authorization=alex_token)
        self.assertEqual(roster_deny.exception.status_code, 403)

        # Physiotherapist can view full roster
        roster = api_main.list_patients(authorization=aris_token)
        self.assertGreaterEqual(roster["count"], 4)

        # Cache invalidation: Save Alex's report and verify immediate visibility
        api_main.list_session_reports(authorization=alex_token)
        api_main.save_session_report(
            api_main.SessionReportCreate(
                exercise="elbow_flexion",
                joint="right_elbow",
                duration_seconds=22.0,
                repetitions=6,
                rom=135.0,
                target_reached=True,
                patient_id=reg["user"]["patient_id"],
            ),
            authorization=alex_token,
        )
        alex_reports = api_main.list_session_reports(authorization=alex_token)
        self.assertEqual(alex_reports["count"], 1)

    def test_rate_limiter_blocks_burst(self):
        limiter = api_main.SlidingWindowRateLimiter()
        for _ in range(3):
            ok, _ = limiter.check_dual("10.0.0.1", "sarah@mmx.health", "auth", ip_limit=10, user_limit=3, window_seconds=60.0)
            self.assertTrue(ok)
        # Even from a rotated IP, the per-user limit blocks the 4th attempt
        ok, retry_after = limiter.check_dual("10.0.0.99", "sarah@mmx.health", "auth", ip_limit=10, user_limit=3, window_seconds=60.0)
        self.assertFalse(ok)
        self.assertGreaterEqual(retry_after, 1)

    def test_privilege_escalation_and_bruteforce_lockout(self):
        # Unauthenticated registration as physiotherapist must be blocked (403)
        with self.assertRaises(HTTPException) as esc_ctx:
            api_main.register(
                api_main.RegisterRequest(
                    username="attacker@gmail.com",
                    full_name="Attacker",
                    password="password123",
                    verification_code="123456",
                    role="physiotherapist",
                ),
                authorization=None,
            )
        self.assertEqual(esc_ctx.exception.status_code, 403)

        # 5 consecutive failed logins trigger account lockout (429)
        for i in range(4):
            with self.assertRaises(HTTPException) as fail_ctx:
                api_main.login(api_main.LoginRequest(username="marcus@mmx.health", password=f"bad{i}pass"))
            self.assertEqual(fail_ctx.exception.status_code, 401)
        with self.assertRaises(HTTPException) as lock_ctx:
            api_main.login(api_main.LoginRequest(username="marcus@mmx.health", password="bad4pass"))
        self.assertEqual(lock_ctx.exception.status_code, 429)


if __name__ == "__main__":
    unittest.main()
