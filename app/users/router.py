from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, require_admin
from app.database import get_db
from app.users import crud, service
from app.users.models import User
from app.users.schemas import UserCreate, UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/register", response_model=UserRead, status_code=201)
def register_user(data: UserCreate, db: Session = Depends(get_db)):
    return service.register_user(db, data)


@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)):
    return user


@router.get("", response_model=list[UserRead])
def list_users(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return crud.get_all_users(db, limit, offset)


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return service.get_user(db, user_id, user)


@router.patch("/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    data: UserUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.update_user(db, user_id, data, user)


@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    service.delete_user(db, user_id, user)
    return Response(status_code=204)
