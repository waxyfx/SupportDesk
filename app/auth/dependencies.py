import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import AuthSession
from app.auth.security import decode_access_token
from app.database import get_db
from app.time import utc_now
from app.users.models import User

bearer = HTTPBearer(auto_error=False)


def unauthorized():
    return HTTPException(
        401, "Invalid or expired credentials", headers={"WWW-Authenticate": "Bearer"}
    )


def get_current_session(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
):
    if credentials is None:
        raise unauthorized()
    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.InvalidTokenError:
        raise unauthorized()
    query = select(AuthSession).where(
        AuthSession.id == payload["sid"],
        AuthSession.user_id == int(payload["sub"]),
        AuthSession.revoked.is_(False),
        AuthSession.expires_at > utc_now(),
    )
    session = db.scalar(query)
    if session is None:
        raise unauthorized()
    return session


def get_current_user(
    session: AuthSession = Depends(get_current_session),
    db: Session = Depends(get_db),
):
    user = db.get(User, session.user_id)
    if user is None or not user.is_active:
        raise unauthorized()
    return user


def require_admin(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(403, "Administrator permission required")
    return user
