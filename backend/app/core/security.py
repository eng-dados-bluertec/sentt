"""Password hashing (Bcrypt) and JWT encode/decode. Company and user id from token only."""
from datetime import datetime, timezone, timedelta
from typing import Any

import bcrypt
from jose import JWTError, jwt

from app.core.config import get_settings

# Bcrypt limit is 72 bytes; truncate to avoid ValueError when hashing/verifying
_MAX_BCRYPT_BYTES = 72


def _to_b72(plain: str) -> bytes:
    b = plain.encode("utf-8")
    return b[: _MAX_BCRYPT_BYTES] if len(b) > _MAX_BCRYPT_BYTES else b


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(_to_b72(plain), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(_to_b72(plain), hashed.encode("utf-8"))


def create_access_token(
    *,
    sub: int,
    company_id: int,
    email: str,
    exp_minutes: int | None = None,
) -> str:
    """Encode JWT with sub (user id), company_id, email. Never trust client for company_id."""
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=exp_minutes or settings.jwt_expire_minutes
    )
    payload: dict[str, Any] = {
        "sub": str(sub),
        "company_id": company_id,
        "email": email,
        "exp": expire,
    }
    return jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict[str, Any] | None:
    """Decode and validate JWT; return payload or None if invalid/expired."""
    try:
        settings = get_settings()
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
        return payload
    except JWTError:
        return None
