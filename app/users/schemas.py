from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.enums import UserRole
from app.schemas import InputModel, UpdateModel


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime


class UserCreate(InputModel):
    email: EmailStr = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)


class UserUpdate(UpdateModel):
    email: EmailStr | None = Field(default=None, max_length=254)
    password: str | None = Field(default=None, min_length=8, max_length=128)
    is_active: bool | None = None
    role: UserRole | None = None
