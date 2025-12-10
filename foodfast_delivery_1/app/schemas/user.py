# app/schemas/user.py
from pydantic import BaseModel, EmailStr, Field
from typing import Literal
import uuid

class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    phone: str | None = None

class UserRegister(UserBase):
    password: str = Field(..., min_length=6)
    role: Literal["user", "admin"] = "user"   # mặc định là user

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: uuid.UUID
    email: EmailStr
    full_name: str
    role: str
    phone: str | None

    class Config:
        from_attributes = True