from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=20, max_length=200)
    password: str = Field(min_length=8, max_length=128)


class RoleData(BaseModel):
    name: str


class UserData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    full_name: str
    hospital_id: UUID | None
    roles: list[RoleData]
    permissions: list[str]


class SessionData(BaseModel):
    expires_at: datetime


class PasswordResetData(BaseModel):
    accepted: bool
    development_token: str | None = None