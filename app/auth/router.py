from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.auth import service
from app.auth.dependencies import get_current_session, get_current_user
from app.auth.models import AuthSession
from app.auth.schemas import LoginRequest, RefreshRequest, TokenResponse
from app.database import get_db
from app.users.models import User
from app.users.schemas import UserCreate, UserRead
from app.users.service import register_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    return register_user(db, data)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    return service.login(db, data.email, data.password)


@router.post("/refresh", response_model=TokenResponse)
def refresh(data: RefreshRequest, db: Session = Depends(get_db)):
    return service.refresh(db, data.refresh_token)


@router.post("/logout", status_code=204)
def logout(
    session: AuthSession = Depends(get_current_session),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service.logout(db, session)
    return Response(status_code=204)
