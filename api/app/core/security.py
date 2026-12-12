import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

_hasher = PasswordHash.recommended()  # Argon2

# प्रयोगकर्ता नभेटिँदा पनि समय बराबर राख्न प्रयोग हुने dummy hash
_DUMMY_HASH = _hasher.hash("dummy-password-for-timing")


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    """password_hash None भए पनि dummy जाँच गरेर समय बराबर राख्छ।"""
    if password_hash is None:
        _hasher.verify(password, _DUMMY_HASH)
        return False
    return _hasher.verify(password, password_hash)


def create_access_token(user_id: UUID) -> tuple[str, int]:
    """(token, सेकेन्डमा म्याद) फर्काउँछ।"""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_minutes),
        "jti": str(uuid4()),
        "type": "access",
    }
    token = jwt.encode(
        payload, settings.jwt_secret, algorithm=settings.jwt_algorithm
    )
    return token, settings.access_token_minutes * 60


def decode_access_token(token: str) -> dict:
    """अवैध वा म्याद सकिएको भए jwt.PyJWTError उठाउँछ।"""
    payload = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[settings.jwt_algorithm],  # अनिवार्य
        options={"require": ["exp", "iat", "sub", "type"]},
    )
    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("wrong token type")
    return payload


def hash_refresh_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def generate_refresh_token() -> tuple[str, str]:
    """(कच्चा token, SHA-256 hash) फर्काउँछ। DB मा hash मात्र राख्ने।"""
    raw = secrets.token_urlsafe(48)
    return raw, hash_refresh_token(raw)
