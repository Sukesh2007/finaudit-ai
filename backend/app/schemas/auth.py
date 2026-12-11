from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints
from typing_extensions import Annotated

PasswordInput = Annotated[str, StringConstraints(min_length=12, max_length=128)]


class RegisterRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    password: PasswordInput


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class AuthenticatedUser(BaseModel):
    id: UUID
    full_name: str
    email: EmailStr
    status: Literal["pending", "active", "disabled"]
    roles: list[str]
    created_at: datetime


class RegisterResponse(BaseModel):
    user: AuthenticatedUser
    message: str


class LoginResponse(BaseModel):
    user: AuthenticatedUser
    csrf_token: str


class CsrfResponse(BaseModel):
    csrf_token: str

