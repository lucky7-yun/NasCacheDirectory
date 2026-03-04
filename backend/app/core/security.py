from datetime import datetime, timedelta, timezone
from typing import Any, Optional
import hashlib
import os
import binascii

from jose import jwt

from app.core.config import settings


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        # expected format: pbkdf2_sha256$<iterations>$<salt_hex>$<hash_hex>
        parts = hashed_password.split("$")
        if parts[0] != "pbkdf2_sha256":
            return False
        iterations = int(parts[1])
        salt = binascii.unhexlify(parts[2])
        stored = parts[3]
        dk = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt, iterations)
        return binascii.hexlify(dk).decode("ascii") == stored
    except Exception:
        return False


def get_password_hash(password: str) -> str:
    iterations = 100_000
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"pbkdf2_sha256${iterations}${binascii.hexlify(salt).decode('ascii')}${binascii.hexlify(dk).decode('ascii')}"


def create_access_token(
    subject: Any,
    expires_delta: Optional[timedelta] = None,
) -> str:
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    return encoded_jwt

