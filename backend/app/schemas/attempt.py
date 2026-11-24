from typing import Optional, List, Dict, Literal
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.schemas.question import QuestionStudentResponse


class SavedAnswerInfo(BaseModel):
    question_id: int
    selected_option: Optional[str] = None
    is_marked_for_review: bool = False
    answered_at: Optional[datetime] = None


class ExamStartResponse(BaseModel):
    attempt_id: int
    examination_id: int
    examination_title: str
    examination_code: str
    started_at: datetime
    server_deadline: datetime
    server_current_time: datetime
    remaining_seconds: int
    status: str
    total_questions: int
    duration_minutes: int
    questions: List[QuestionStudentResponse]
    saved_answers: Dict[int, SavedAnswerInfo]

    model_config = ConfigDict(from_attributes=True)


class SaveAnswerRequest(BaseModel):
    question_id: int
    selected_option: Optional[Literal["A", "B", "C", "D"]] = None
    is_marked_for_review: bool = False


class SaveAnswerResponse(BaseModel):
    status: str = "saved"
    question_id: int
    selected_option: Optional[str] = None
    is_marked_for_review: bool
    remaining_seconds: int


class ExamSubmitResponse(BaseModel):
    status: str
    attempt_id: int
    submitted_at: datetime
    message: str
    result_available: bool
    result_id: Optional[int] = None
