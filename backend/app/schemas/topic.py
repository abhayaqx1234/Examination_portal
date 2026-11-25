from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class TopicBase(BaseModel):
    subject_id: int
    name: str = Field(..., min_length=2, max_length=100)
    code: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None


class TopicCreate(TopicBase):
    pass


class TopicUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    code: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None


class TopicResponse(TopicBase):
    id: int
    subject_name: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
