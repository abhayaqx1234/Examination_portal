from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ExamAssignRequest(BaseModel):
    student_ids: List[int]


class ExamAssignmentResponse(BaseModel):
    id: int
    examination_id: int
    student_id: int
    student_name: str
    student_email: str
    student_username: str
    student_id_code: str
    assigned_at: datetime

    model_config = ConfigDict(from_attributes=True)
