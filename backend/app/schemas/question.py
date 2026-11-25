from typing import Optional, List, Literal
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class QuestionBase(BaseModel):
    subject_id: int
    topic_id: Optional[int] = None
    category_id: Optional[int] = None
    question_text: str = Field(..., min_length=5)
    option_a: str = Field(..., min_length=1)
    option_b: str = Field(..., min_length=1)
    option_c: str = Field(..., min_length=1)
    option_d: str = Field(..., min_length=1)
    marks: float = Field(default=1.0, gt=0)
    negative_marks: float = Field(default=0.0, ge=0)
    difficulty: Literal["easy", "medium", "hard"] = "medium"


class QuestionCreate(QuestionBase):
    correct_option: Literal["A", "B", "C", "D"]
    explanation: Optional[str] = None


class QuestionUpdate(BaseModel):
    subject_id: Optional[int] = None
    topic_id: Optional[int] = None
    category_id: Optional[int] = None
    question_text: Optional[str] = Field(None, min_length=5)
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    correct_option: Optional[Literal["A", "B", "C", "D"]] = None
    explanation: Optional[str] = None
    marks: Optional[float] = Field(None, gt=0)
    negative_marks: Optional[float] = Field(None, ge=0)
    difficulty: Optional[Literal["easy", "medium", "hard"]] = None
    is_active: Optional[bool] = None


class QuestionAdminResponse(QuestionBase):
    id: int
    correct_option: Literal["A", "B", "C", "D"]
    explanation: Optional[str] = None
    is_active: bool
    subject_name: Optional[str] = None
    topic_name: Optional[str] = None
    category_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuestionStudentResponse(BaseModel):
    """Question schema for student during exam attempt: sensitive correct_option and explanation are stripped."""
    id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    marks: float
    negative_marks: float
    difficulty: str
    topic_name: Optional[str] = None
    question_order: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class QuestionListResponse(BaseModel):
    total: int
    questions: List[QuestionAdminResponse]


class ImportOnlineRequest(BaseModel):
    subject_id: int
    topic_id: Optional[int] = None
    topic_url_or_path: str
    max_questions: int = Field(default=10, ge=1, le=50)
