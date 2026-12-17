from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    phone: str | None = None


RoleName = Literal["LECTURER", "HOD", "DEAN", "SUPPORT_STAFF", "ADMIN"]


class RoleAssign(BaseModel):
    role: RoleName
    department_id: int | None = None


class GrantOut(BaseModel):
    user_id: int
    role: str
    scope_type: str
    department_id: int | None
