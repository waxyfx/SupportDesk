import secrets
from datetime import timedelta
from uuid import uuid4

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.auth.dependencies import unauthorized
from app.auth.models import AuthSession
from app.auth.security import (
    create_access_token,
    dummy_password_hash,
    hash_refresh_token,
    verify_password,
)
from app.config import settings
from app.time import utc_now
from app.users.crud import get_user_by_email
from app.users.models import User


def token_response(user_id: int, session_id: str, refresh_token: str):
    return {
        "access_token": create_access_token(user_id, session_id),
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.access_token_minutes * 60,
    }


def login(db: Session, email: str, password: str):
    user = get_user_by_email(db, email.lower())
    hashed_password = dummy_password_hash
    if user is not None:
        hashed_password = user.hashed_password
    valid_password = verify_password(password, hashed_password)
    if user is None or not valid_password or not user.is_active:
        raise unauthorized()
    refresh_token = secrets.token_urlsafe(48)
    session = AuthSession(
        id=str(uuid4()),
        user_id=user.id,
        refresh_token_hash=hash_refresh_token(refresh_token),
        expires_at=utc_now() + timedelta(days=settings.refresh_token_days),
    )
    db.add(session)
    db.commit()
    return token_response(user.id, session.id, refresh_token)


def refresh(db: Session, refresh_token: str):
    query = (
        select(AuthSession)
        .where(
            AuthSession.refresh_token_hash == hash_refresh_token(refresh_token),
            AuthSession.revoked.is_(False),
            AuthSession.expires_at > utc_now(),
        )
        .with_for_update()
    )
    session = db.scalar(query)
    if session is None:
        raise unauthorized()
    user = db.get(User, session.user_id)
    if user is None or not user.is_active:
        raise unauthorized()
    new_refresh_token = secrets.token_urlsafe(48)
    session.refresh_token_hash = hash_refresh_token(new_refresh_token)
    db.commit()
    return token_response(user.id, session.id, new_refresh_token)


def logout(db: Session, session: AuthSession):
    session.revoked = True
    db.commit()


def revoke_user_sessions(db: Session, user_id: int):
    db.execute(update(AuthSession).where(AuthSession.user_id == user_id).values(revoked=True))
