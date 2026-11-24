from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict


class LoginRequest(BaseModel):
    username_or_email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_id: int
    username: str
    email: str
    full_name: Optional[str] = None
    student_id: Optional[str] = None  # Roll number if student


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    is_active: bool
    full_name: Optional[str] = None
    student_id: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
