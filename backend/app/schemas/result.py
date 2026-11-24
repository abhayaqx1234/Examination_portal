from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class QuestionResultDetail(BaseModel):
    question_id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    selected_option: Optional[str] = None
    correct_option: Optional[str] = None
    explanation: Optional[str] = None
    marks_awarded: float
    is_correct: Optional[bool] = None
    difficulty: str


class ResultResponse(BaseModel):
    id: int
    attempt_id: int
    examination_id: int
    examination_title: str
    examination_code: str
    student_id: int
    student_name: str
    student_roll_no: str
    total_questions: int
    attempted_questions: int
    correct_answers: int
    incorrect_answers: int
    unattempted_questions: int
    total_marks: float
    obtained_marks: float
    percentage: float
    pass_percentage: float
    is_passed: bool
    status: str  # 'PASSED' or 'FAILED'
    evaluated_at: datetime
    can_view_answers: bool = True
    message: Optional[str] = None
    question_breakdown: Optional[List[QuestionResultDetail]] = None

    model_config = ConfigDict(from_attributes=True)


class ExamResultsSummary(BaseModel):
    examination_id: int
    examination_title: str
    total_attempts: int
    total_passed: int
    total_failed: int
    pass_percentage: float
    average_score: float
    highest_score: float
    lowest_score: float
    results: List[ResultResponse]
