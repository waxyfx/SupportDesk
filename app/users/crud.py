from sqlalchemy import select 
from sqlalchemy.orm import Session

from .models import User


def get_user(db: Session, email: str):
    query = select(User).where(User.email == email)
    result_execute = db.execute(query)
    user = result_execute.scalar_one_or_none()
    return user

def create_user(db: Session , email: str , hashed_password: str):
    user = User(email=email , hashed_password=hashed_password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_by_id(db: Session, user_id: int):
    query = select(User).where(User.id == user_id)
    result_execute = db.execute(query)
    user = result_execute.scalar_one_or_none()
    return user