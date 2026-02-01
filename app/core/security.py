from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a plain password."""
    return pwd_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a plain password against a stored hash."""
    return pwd_context.verify(password, hashed_password)


def create_access_token(subject: str | int, expires_minutes: int | None = None) -> str:
    """
    Create a JWT access token.

    - subject: what you want to store in `sub` (email or user_id).
    - expires_minutes: override default expiry.
    """
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload: dict[str, Any] = {
        "sub": str(subject),
        "iat": int(now.timestamp()),
        "exp": expire,
    }

    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    """
    Decode and validate JWT token. Raises JWTError if invalid.
    """
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])


def get_subject_from_token(token: str) -> str:
    """
    Extract 'sub' from token after validation.
    Raises JWTError if token invalid or missing 'sub'.
    """
    payload = decode_token(token)
    sub = payload.get("sub")
    if not sub or not isinstance(sub, str):
        raise JWTError("Token missing subject")
    return sub
