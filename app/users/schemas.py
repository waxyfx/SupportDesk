from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime

class UserCreate(BaseModel):
    email: EmailStr = Field(min_length=7, max_length=254)
    password: str = Field(min_length=8, max_length=255)


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    is_active: bool | None = None

# Original version (disabled)
# from pydantic import BaseModel , ConfigDict , Field , EmailStr
#
#
# class UserRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#     
#     id: int
#     email: str
#     role: str
#
# class UserCreate(BaseModel):
#     email: EmailStr = Field(min_length=7, max_length=254)
#     password: str = Field(min_length=8, max_length=255)
