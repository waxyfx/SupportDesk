import hashlib
import secrets
from datetime import timedelta

import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from app.config import settings
from app.time import utc_now

password_hasher = PasswordHash.recommended()
dummy_password_hash = password_hasher.hash(secrets.token_urlsafe(32))


def verify_password(password: str, hashed_password: str):
    try:
        return password_hasher.verify(password, hashed_password)
    except (UnknownHashError, ValueError):
        return False


def hash_refresh_token(token: str):
    return hashlib.sha256(token.encode()).hexdigest()


def create_access_token(user_id: int, session_id: str):
    now = utc_now()
    payload = {
        "sub": str(user_id),
        "sid": session_id,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_minutes),
        "iss": "supportdesk",
        "aud": "supportdesk-api",
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_access_token(token: str):
    payload = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=["HS256"],
        issuer="supportdesk",
        audience="supportdesk-api",
        options={"require": ["sub", "sid", "type", "iat", "exp", "iss", "aud"]},
    )
    if payload["type"] != "access" or not isinstance(payload["sid"], str):
        raise jwt.InvalidTokenError("Invalid token type or session")
    if not payload["sub"].isdigit() or int(payload["sub"]) <= 0:
        raise jwt.InvalidTokenError("Invalid subject")
    return payload
