from sqlalchemy.orm import Session 
from . import crud 
from app.users.schemas import UserCreate

from pwdlib import PasswordHash

password_hasher = PasswordHash.recommended()

def register_user(db: Session, user_data: UserCreate):
    existing_users = crud.get_user_by_email(db, user_data.email.lower())
    user_data.password
    hashed_password = password_hasher.hash(user_data.password)
    if existing_users is not None:
        return None

    return crud.create_user(db, user_data.email.lower(), hashed_password)

def get_user_by_id(db: Session, user_id: int):
    user = crud.get_user_by_id(db, user_id)
    if user is None:
        return None
    return user

def get_all_users(db: Session):
    return crud.get_all_users(db)

def update_user(db: Session, user_id: int, user_data: dict):
    values = {key: value.value if hasattr(value, "value") else value for key, value in user_data.items() if value is not None}
    if "email" in values:
        values["email"] = values["email"].lower()
        existing = crud.get_user_by_email(db, values["email"])
        if existing is not None and existing.id != user_id:
            raise ValueError("Email is already registered")
    return crud.update_user(db, user_id, values)


def delete_user(db: Session, user_id: int):
    return crud.delete_user(db, user_id)

# Original version (disabled)
# from sqlalchemy.orm import Session 
# from pwdlib import PasswordHash
#
# from . import crud 
# from app.users.schemas import UserCreate
#
# hasher = PasswordHash.recommended()
#
# def register_user(db: Session, user_data: UserCreate):
#     existing_users = crud.get_user(db, user_data.email)
#     if existing_users is not None:
#         return None
#
#     hashed_password = hasher.hash(user_data.password)
#
#     return crud.create_user(db, user_data.email , hashed_password)
