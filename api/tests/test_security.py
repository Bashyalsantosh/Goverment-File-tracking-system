from uuid import uuid4

import jwt
import pytest

from app.core import security


def test_password_hash_and_verify():
    h = security.hash_password("a-long-secure-passphrase")
    assert h != "a-long-secure-passphrase"
    assert security.verify_password("a-long-secure-passphrase", h)
    assert not security.verify_password("wrong-password-123", h)


def test_verify_with_missing_hash_is_false():
    assert security.verify_password("anything", None) is False


def test_access_token_roundtrip():
    uid = uuid4()
    token, expires_in = security.create_access_token(uid)
    payload = security.decode_access_token(token)
    assert payload["sub"] == str(uid)
    assert payload["type"] == "access"
    assert expires_in > 0


def test_tampered_token_rejected():
    token, _ = security.create_access_token(uuid4())
    with pytest.raises(jwt.PyJWTError):
        security.decode_access_token(token[:-2] + "xx")


def test_refresh_token_hash_is_stable_and_not_raw():
    raw, hashed = security.generate_refresh_token()
    assert raw != hashed
    assert security.hash_refresh_token(raw) == hashed
    assert len(hashed) == 64
