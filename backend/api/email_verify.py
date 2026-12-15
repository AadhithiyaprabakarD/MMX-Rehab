"""
MMX Email Validation, DNS MX Verification & Real SMTP OTP Delivery

Prevents non-existent, malformed, or disposable email addresses from signing up
by validating syntax, rejecting known disposable/dummy domains, verifying real
DNS MX mail-exchanger records, and delivering 6-digit verification codes via TLS SMTP.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Dict

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
BACKEND_ENV_PATH = Path(__file__).resolve().parents[1] / ".env"

DISPOSABLE_OR_DUMMY_DOMAINS = {
    "example.com",
    "example.org",
    "example.net",
    "test.com",
    "invalid",
    "localhost",
    "mailinator.com",
    "tempmail.com",
    "temp-mail.org",
    "guerrillamail.com",
    "yopmail.com",
    "10minutemail.com",
    "trashmail.com",
    "fakeinbox.com",
    "sharklasers.com",
    "getnada.com",
    "dispostable.com",
}


def _load_backend_env() -> None:
    """Load key=value pairs from backend/.env into os.environ if not already set."""
    if not BACKEND_ENV_PATH.exists():
        return
    try:
        for raw_line in BACKEND_ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val
    except Exception:
        pass


def check_domain_has_mx(domain: str, timeout_seconds: float = 4.0) -> bool:
    """Verify via DNS MX lookup that the domain actually exists and can receive email."""
    clean_domain = domain.strip().lower()
    if not clean_domain or clean_domain in DISPOSABLE_OR_DUMMY_DOMAINS:
        return False

    try:
        proc = subprocess.run(
            ["nslookup", "-type=mx", clean_domain],
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        combined = f"{proc.stdout}\n{proc.stderr}".lower()
        return "mail exchanger" in combined or "mx preference" in combined
    except Exception:
        return False


def validate_email_for_signup(email: str, verify_mx: bool = True) -> str:
    """Validate email format, block disposable domains, and verify DNS MX record."""
    norm = email.strip().lower()
    if not EMAIL_REGEX.match(norm):
        raise ValueError("Please enter a valid email address.")

    domain = norm.rsplit("@", 1)[1]
    if domain in DISPOSABLE_OR_DUMMY_DOMAINS:
        raise ValueError("Disposable or placeholder email domains are not allowed.")

    if verify_mx and not check_domain_has_mx(domain):
        raise ValueError("Email domain does not exist or cannot receive email.")

    return norm


def _find_ssl_python() -> str | None:
    candidates = [
        r"C:\Users\Aadhi\AppData\Local\Python\pythoncore-3.15-64\python.exe",
        "python",
    ]
    for exe in candidates:
        if exe == "python" or Path(exe).exists():
            return exe
    return None


def send_verification_email(to_email: str, code: str) -> Dict[str, object]:
    """
    Send a 6-digit verification code via real TLS SMTP.
    Raises RuntimeError if SMTP credentials are not configured or delivery fails.
    """
    _load_backend_env()
    smtp_host = os.environ.get("MMX_SMTP_HOST", "").strip()
    smtp_port = int(os.environ.get("MMX_SMTP_PORT", "587"))
    smtp_user = os.environ.get("MMX_SMTP_USER", "").strip()
    smtp_pass = os.environ.get("MMX_SMTP_PASS", "").strip()
    smtp_from = os.environ.get("MMX_SMTP_FROM", smtp_user or "noreply@mmx.health").strip()

    if not (smtp_host and smtp_user and smtp_pass):
        raise RuntimeError(
            "Email delivery is not configured on the server. "
            "Configure MMX_SMTP_HOST, MMX_SMTP_USER, and MMX_SMTP_PASS in backend/.env."
        )

    subject = "MMX Rehabilitation — Verify Your Email Address"
    body = (
        f"Your MMX verification code is: {code}\n\n"
        "This code expires in 10 minutes. If you did not request this signup, please ignore this email."
    )

    try:
        import smtplib
        import ssl
        from email.message import EmailMessage

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = smtp_from
        msg["To"] = to_email
        msg.set_content(body)
        ctx = ssl.create_default_context()
        with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
            server.starttls(context=ctx)
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return {"delivered": True, "mode": "smtp"}
    except ImportError:
        # Fallback for minimal embedded Python builds missing _ssl (pass payload via stdin, not args)
        py_exe = _find_ssl_python()
        if not py_exe:
            raise RuntimeError("No SSL-enabled Python runtime available for SMTP TLS.")
        helper = (
            "import json, smtplib, ssl, sys\n"
            "from email.message import EmailMessage\n"
            "cfg = json.load(sys.stdin)\n"
            "msg = EmailMessage()\n"
            "msg['Subject'] = cfg['subject']\n"
            "msg['From'] = cfg['from']\n"
            "msg['To'] = cfg['to']\n"
            "msg.set_content(cfg['body'])\n"
            "with smtplib.SMTP(cfg['host'], int(cfg['port']), timeout=15) as s:\n"
            "    s.starttls(context=ssl.create_default_context())\n"
            "    s.login(cfg['user'], cfg['password'])\n"
            "    s.send_message(msg)\n"
        )
        payload = json.dumps({
            "host": smtp_host,
            "port": smtp_port,
            "user": smtp_user,
            "password": smtp_pass,
            "from": smtp_from,
            "to": to_email,
            "subject": subject,
            "body": body,
        })
        proc = subprocess.run(
            [py_exe, "-c", helper],
            input=payload,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"SMTP delivery failed: {proc.stderr.strip() or 'Unknown error'}")
        return {"delivered": True, "mode": "smtp"}
