from sqlalchemy.orm import Session 
from pwdlib import PasswordHash

from . import crud 
from app.users.schemas import UserCreate , UserRead

hasher = PasswordHash.recommended()

def register_user(db: Session, user_data: UserCreate):
    existing_users = crud.get_user(db, user_data.email)
    if existing_users is not None:
        return None

    hashed_password = hasher.hash(user_data.password)

    return crud.create_user(db, user_data.email , hashed_password)

def get_user_by_id(db: Session, user_id: int):
    user = crud.get_user(db, user_id.id)
    if user is None:
        return None
    return user

def get_all_users(db: Session):
    return crud.get_all_users(db)

def get_user(db: Session, get_user: UserRead):
    user = crud.get_user(db, get_user.email)
    if user is None:
        return None
    return user

def update_user(db: Session, user_id: int, user_data: dict):
    return crud.update_user(
        db, user_id, user_data["email"], user_data["role"]
    )


def delete_user(db: Session, user_id: int):
    return crud.delete_user(db, user_id)
