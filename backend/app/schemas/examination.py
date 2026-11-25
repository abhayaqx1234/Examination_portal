from typing import Optional, List, Literal
from datetime import datetime
from pydantic import BaseModel, Field, model_validator, ConfigDict


class ExamQuestionItem(BaseModel):
    question_id: int
    marks: Optional[float] = None
    negative_marks: Optional[float] = None
    question_order: Optional[int] = None


class ExaminationBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    code: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None
    category_id: Optional[int] = None
    subject_id: Optional[int] = None
    duration_minutes: int = Field(..., gt=0)
    pass_percentage: float = Field(default=40.0, ge=0.0, le=100.0)
    start_time: datetime
    end_time: datetime
    is_assigned_only: bool = False
    shuffle_questions: bool = False
    result_release_policy: Literal["immediate", "after_exam_end", "manual"] = "immediate"

    @model_validator(mode="after")
    def validate_times(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be strictly after start_time.")
        return self


class ExaminationCreate(ExaminationBase):
    question_ids: Optional[List[int]] = None
    question_items: Optional[List[ExamQuestionItem]] = None


class ExaminationUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    code: Optional[str] = Field(None, min_length=2, max_length=50)
    description: Optional[str] = None
    category_id: Optional[int] = None
    subject_id: Optional[int] = None
    duration_minutes: Optional[int] = Field(None, gt=0)
    pass_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    is_active: Optional[bool] = None
    is_published: Optional[bool] = None
    is_assigned_only: Optional[bool] = None
    shuffle_questions: Optional[bool] = None
    result_release_policy: Optional[Literal["immediate", "after_exam_end", "manual"]] = None
    question_ids: Optional[List[int]] = None
    question_items: Optional[List[ExamQuestionItem]] = None


class ExamQuestionDetail(BaseModel):
    id: int
    question_id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str
    marks: float
    negative_marks: float
    question_order: int
    difficulty: str


class ExaminationAdminResponse(BaseModel):
    id: int
    title: str
    code: str
    description: Optional[str] = None
    category_id: Optional[int] = None
    category_name: Optional[str] = None
    subject_id: Optional[int] = None
    subject_name: Optional[str] = None
    duration_minutes: int
    total_marks: float
    pass_percentage: float
    start_time: datetime
    end_time: datetime
    is_active: bool
    is_published: bool
    is_assigned_only: bool = False
    shuffle_questions: bool
    result_release_policy: str
    question_count: int
    questions: Optional[List[ExamQuestionDetail]] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ExaminationStudentCard(BaseModel):
    id: int
    title: str
    code: str
    description: Optional[str] = None
    category_name: Optional[str] = None
    subject_name: Optional[str] = None
    duration_minutes: int
    total_marks: float
    pass_percentage: float
    start_time: datetime
    end_time: datetime
    is_assigned_only: bool = False
    question_count: int
    is_available: bool
    attempt_status: Optional[str] = None  # None, 'in_progress', 'submitted', 'timed_out'
    attempt_id: Optional[int] = None
    result_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)
