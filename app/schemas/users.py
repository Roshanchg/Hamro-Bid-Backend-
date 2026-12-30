from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CreateUser(BaseModel):
    full_name: str = Field(min_length=3)
    email: EmailStr = Field(min_length=5)
    password: str = Field(min_length=8)


class LoginUser(BaseModel):
    email: EmailStr = Field(min_length=5)
    password: str = Field(min_length=8)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    email: EmailStr
    full_name: str
    created_at: datetime
    profile_img_path: str


class UserPublic(BaseModel):
    id: UUID
    full_name: str
    profile_img_path: str


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    otp: str
    new_password: str


class OTPRequest(BaseModel):
    email: EmailStr
