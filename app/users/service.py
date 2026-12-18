from sqlalchemy.orm import Session 
from pwdlib import PasswordHash

from . import crud 
from app.users.schemas import UserCreate

hasher = PasswordHash.recommended()

def register_user(db: Session, user_data: UserCreate):
    existing_users = crud.get_user(db, user_data.email)
    if existing_users is not None:
        return None

    hashed_password = hasher.hash(user_data.password)

    return crud.create_user(db, user_data.email , hashed_password)

def get_user_by_id(db: Session, user_id: int):