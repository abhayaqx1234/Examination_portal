from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class StudentCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    student_id: str = Field(..., min_length=1, max_length=50)  # Roll Number / Enrollment ID
    full_name: str = Field(..., min_length=2, max_length=100)
    phone: Optional[str] = None
    department: Optional[str] = None


class StudentUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    phone: Optional[str] = None
    department: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=6)
    is_active: Optional[bool] = None


class StudentResponse(BaseModel):
    id: int
    user_id: int
    username: str
    email: str
    student_id: str
    full_name: str
    phone: Optional[str] = None
    department: Optional[str] = None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StudentListResponse(BaseModel):
    total: int
    students: List[StudentResponse]
