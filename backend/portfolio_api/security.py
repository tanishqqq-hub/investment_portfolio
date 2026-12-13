from datetime import datetime, timedelta, timezone

import jwt
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from portfolio_api.settings import get_settings


password_hasher = PasswordHash.recommended()
_dummy_password_hash = password_hasher.hash("not-a-real-user-password")


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, stored_hash: str | None) -> bool:
    encoded_hash = stored_hash or _dummy_password_hash
    try:
        valid = password_hasher.verify(password, encoded_hash)
    except (
        InvalidHashError,
        UnknownHashError,
        VerificationError,
        VerifyMismatchError,
    ):
        valid = False
    return valid and stored_hash is not None


def create_access_token(user_id: int) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_access_token_minutes),
        "iss": "investment-portfolio",
        "aud": "investment-portfolio-api",
    }
    return jwt.encode(claims, settings.jwt_secret_key, algorithm="HS256")


def decode_access_token(token: str) -> int:
    settings = get_settings()
    claims = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=["HS256"],
        audience="investment-portfolio-api",
        issuer="investment-portfolio",
        options={"require": ["exp", "iat", "sub"]},
    )
    subject = claims.get("sub")
    if not isinstance(subject, str) or not subject.isdigit():
        raise jwt.InvalidTokenError("Invalid token subject")
    return int(subject)
