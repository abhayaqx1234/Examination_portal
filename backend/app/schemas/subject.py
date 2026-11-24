from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class SubjectBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    code: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None
    category_id: Optional[int] = None


class SubjectCreate(SubjectBase):
    pass


class SubjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    code: Optional[str] = Field(None, min_length=2, max_length=50)
    description: Optional[str] = None
    category_id: Optional[int] = None


class SubjectResponse(SubjectBase):
    id: int
    category_name: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
