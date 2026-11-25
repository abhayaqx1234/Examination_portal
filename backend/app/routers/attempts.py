from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.dependencies.auth import require_student
from app.models.user import User
from app.models.attempt import ExaminationAttempt
from app.schemas.attempt import (
    ExamStartResponse,
    SaveAnswerRequest,
    SaveAnswerResponse,
    ExamSubmitResponse
)
from app.services import attempt_service

router = APIRouter(prefix="/attempts", tags=["Examination Engine"])


class StartExamPayload(BaseModel):
    exam_id: int


class SubmitExamPayload(BaseModel):
    is_timeout: bool = False


@router.post("/start", response_model=ExamStartResponse, summary="Start or resume an examination (Student only)")
def start_examination(
    payload: StartExamPayload,
    request: Request,
    db: Session = Depends(get_db),
    student_user: User = Depends(require_student)
):
    """
    Initializes a new examination attempt or resumes an ongoing session.
    Returns sanitized questions and current server-computed countdown time.
    """
    client_ip = request.client.host if request.client else None
    student_id = student_user.student_profile.id
    return attempt_service.start_or_resume_exam(
        db,
        exam_id=payload.exam_id,
        student_id=student_id,
        client_ip=client_ip
    )


@router.put("/{attempt_id}/answer", response_model=SaveAnswerResponse, summary="Save or update an answer (Student only)")
def save_answer(
    attempt_id: int,
    answer_in: SaveAnswerRequest,
    db: Session = Depends(get_db),
    student_user: User = Depends(require_student)
):
    """
    Persists an answer option or mark-for-review state to the database.
    Validates deadline before saving.
    """
    student_id = student_user.student_profile.id
    return attempt_service.save_answer(
        db,
        attempt_id=attempt_id,
        student_id=student_id,
        answer_in=answer_in
    )


@router.post("/{attempt_id}/submit", response_model=ExamSubmitResponse, summary="Submit examination (Student only)")
def submit_examination(
    attempt_id: int,
    payload: SubmitExamPayload = SubmitExamPayload(),
    db: Session = Depends(get_db),
    student_user: User = Depends(require_student)
):
    """
    Submits the examination and triggers immediate server-side evaluation.
    Guaranteed idempotent against repeated clicks or network retries.
    """
    student_id = student_user.student_profile.id
    return attempt_service.submit_exam(
        db,
        attempt_id=attempt_id,
        student_id=student_id,
        is_timeout=payload.is_timeout
    )


@router.get("/{attempt_id}/status", summary="Get remaining time and attempt status")
def get_attempt_status(
    attempt_id: int,
    db: Session = Depends(get_db),
    student_user: User = Depends(require_student)
):
    """
    Returns the real-time server deadline and countdown synchronization.
    """
    student_id = student_user.student_profile.id
    attempt = db.query(ExaminationAttempt).filter(
        ExaminationAttempt.id == attempt_id,
        ExaminationAttempt.student_id == student_id
    ).first()

    if not attempt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attempt not found.")

    now = datetime.now(timezone.utc)
    deadline = attempt.server_deadline if attempt.server_deadline.tzinfo else attempt.server_deadline.replace(tzinfo=timezone.utc)
    remaining_secs = max(0, int((deadline - now).total_seconds()))

    return {
        "attempt_id": attempt.id,
        "status": attempt.status,
        "server_current_time": now.isoformat(),
        "server_deadline": deadline.isoformat(),
        "remaining_seconds": remaining_secs,
        "is_expired": now > deadline
    }


@router.post("/sweep-expired", summary="Trigger auto-finalization of expired attempts")
def sweep_expired_attempts(db: Session = Depends(get_db)):
    """
    Evaluates and auto-submits any active attempts whose server deadline has passed.
    Can be called periodically by scheduled task or admin.
    """
    count = attempt_service.sweep_expired_attempts(db)
    return {"message": f"Successfully finalized {count} expired attempt(s).", "count": count}
