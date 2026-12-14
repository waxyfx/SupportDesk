from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.users import service
from app.users.schemas import UserCreate , UserRead

router = APIRouter(prefix="/auth" , tags=["Users"])

@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def add_users(user_data: UserCreate, db: Session = Depends(get_db)):
    user = service.register_user(db, user_data)
    if user is None: 
        raise HTTPException(status_code=409, detail="Such a user already exists")
    return user

@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: id, db: Session = Depends(get_db)):
    return service.get_user_by_id(db, user_id)