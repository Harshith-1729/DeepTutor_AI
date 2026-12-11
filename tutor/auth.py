"""Email/password authentication backed by the application database."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime, timezone

from sqlalchemy import select

from tutor.database import engine, users


_ITERATIONS = 200_000


def _hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERATIONS)
    return f"pbkdf2_sha256${_ITERATIONS}${salt.hex()}${digest.hex()}"


def _verify_password(password: str, encoded: str) -> bool:
    try:
        scheme, iterations, salt_hex, digest_hex = encoded.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations))
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


def create_user(email: str, password: str) -> tuple[bool, str, int | None]:
    clean_email = email.strip().lower()
    if "@" not in clean_email or len(clean_email) > 320:
        return False, "Enter a valid email address.", None
    if len(password) < 8:
        return False, "Password must be at least 8 characters.", None

    now = datetime.now(timezone.utc)
    with engine.begin() as conn:
        existing = conn.execute(select(users.c.id).where(users.c.email == clean_email)).first()
        if existing:
            return False, "An account with that email already exists.", None
        result = conn.execute(users.insert().values(
            email=clean_email,
            password_hash=_hash_password(password),
            created_at=now,
        ))
        user_id = result.inserted_primary_key[0]
    return True, "Account created.", user_id


def authenticate(email: str, password: str) -> tuple[bool, str, int | None]:
    clean_email = email.strip().lower()
    with engine.connect() as conn:
        row = conn.execute(select(users).where(users.c.email == clean_email)).first()
    if not row or not _verify_password(password, row.password_hash):
        return False, "Invalid email or password.", None
    return True, "Signed in.", row.id
