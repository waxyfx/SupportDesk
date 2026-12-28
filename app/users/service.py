from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.security import password_hasher
from app.auth.service import revoke_user_sessions
from app.users import crud
from app.users.models import User
from app.users.schemas import UserCreate, UserUpdate


def register_user(db: Session, data: UserCreate):
    email = data.email.lower()
    if crud.get_user_by_email(db, email) is not None:
        raise HTTPException(409, "Email is already registered")
    try:
        return crud.create_user(db, email, password_hasher.hash(data.password))
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email is already registered")


def get_user(db: Session, user_id: int, current_user: User):
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(403, "You can only access your own profile")
    user = crud.get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(404, "User not found")
    return user


def update_user(db: Session, user_id: int, data: UserUpdate, current_user: User):
    user = get_user(db, user_id, current_user)
    values = data.model_dump(exclude_unset=True)
    if ("role" in values or "is_active" in values) and current_user.role != "admin":
        raise HTTPException(403, "Only administrators can change role or activity")
    if current_user.id == user_id and ("role" in values or "is_active" in values):
        raise HTTPException(403, "Administrators cannot change their own role or activity")
    if "role" in values:
        values["role"] = values["role"].value
    if "email" in values:
        values["email"] = values["email"].lower()
        existing = crud.get_user_by_email(db, values["email"])
        if existing is not None and existing.id != user.id:
            raise HTTPException(409, "Email is already registered")
    if "password" in values:
        values["hashed_password"] = password_hasher.hash(values.pop("password"))
    if values:
        revoke_user_sessions(db, user.id)
    try:
        return crud.update_user(db, user_id, values)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email is already registered")


def delete_user(db: Session, user_id: int, current_user: User):
    get_user(db, user_id, current_user)
    if current_user.id == user_id and current_user.role == "admin":
        raise HTTPException(403, "Administrators cannot delete their own account")
    return crud.delete_user(db, user_id)
