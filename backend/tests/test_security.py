from datetime import datetime, timedelta, timezone

import jwt

import pytest

from portfolio_api.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from portfolio_api.settings import get_settings


def test_password_hash_is_not_the_plaintext_and_verifies() -> None:
    password = "Test-only!Password123"
    encoded = hash_password(password)

    assert encoded != password
    assert verify_password(password, encoded)
    assert not verify_password("not-the-password", encoded)
    assert not verify_password(password, None)
    assert not verify_password(password, "not-a-valid-hash")


def test_access_token_has_signed_user_identity() -> None:
    token = create_access_token(42)

    assert decode_access_token(token) == 42


def test_access_token_rejects_tampering() -> None:
    token = create_access_token(42)

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token + "tampered")


def test_access_token_rejects_expired_claims() -> None:
    settings = get_settings()
    expired = datetime.now(timezone.utc) - timedelta(minutes=1)
    token = jwt.encode(
        {
            "sub": "42",
            "iat": expired - timedelta(minutes=1),
            "exp": expired,
            "iss": "investment-portfolio",
            "aud": "investment-portfolio-api",
        },
        settings.jwt_secret_key,
        algorithm="HS256",
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)
