from datetime import datetime, timezone, timedelta
from typing import Optional, Dict
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.examination import Examination
from app.models.attempt import ExaminationAttempt, StudentAnswer
from app.models.student import Student
from app.schemas.attempt import (
    ExamStartResponse,
    SaveAnswerRequest,
    SaveAnswerResponse,
    ExamSubmitResponse,
    SavedAnswerInfo
)
from app.schemas.question import QuestionStudentResponse
from app.services.evaluation_service import evaluate_attempt, is_result_viewable


def start_or_resume_exam(
    db: Session,
    exam_id: int,
    student_id: int,
    client_ip: Optional[str] = None
) -> ExamStartResponse:
    """
    Starts a new examination attempt or resumes an in-progress session.
    Server timestamps strictly govern remaining time.
    """
    now = datetime.now(timezone.utc)

    exam = db.query(Examination).filter(Examination.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Examination not found.")

    if not exam.is_active or not exam.is_published:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This examination is currently not active or published."
        )

    # Check if student is assigned when exam is private
    if exam.is_assigned_only:
        is_assigned = any(a.student_id == student_id for a in exam.assignments)
        if not is_assigned:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You have not been assigned to this private examination."
            )

    # Check exam scheduling window
    exam_start = exam.start_time if exam.start_time.tzinfo else exam.start_time.replace(tzinfo=timezone.utc)
    exam_end = exam.end_time if exam.end_time.tzinfo else exam.end_time.replace(tzinfo=timezone.utc)

    if now < exam_start:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"This examination has not started yet. Starts at: {exam.start_time.isoformat()}"
        )

    if now > exam_end:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The examination window has already closed."
        )

    # Check for existing attempt
    attempt = db.query(ExaminationAttempt).filter(
        ExaminationAttempt.examination_id == exam.id,
        ExaminationAttempt.student_id == student_id
    ).first()

    if attempt:
        if attempt.status in ["submitted", "timed_out"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You have already submitted this examination. Retakes are not permitted."
            )

        # Check deadline expiry
        deadline = attempt.server_deadline if attempt.server_deadline.tzinfo else attempt.server_deadline.replace(tzinfo=timezone.utc)
        if now > deadline:
            attempt.status = "timed_out"
            attempt.submitted_at = now
            db.commit()
            evaluate_attempt(db, attempt)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Your examination time has expired. The session has been automatically submitted."
            )
    else:
        # Calculate server deadline
        duration_delta = timedelta(minutes=exam.duration_minutes)
        scheduled_deadline = now + duration_delta
        # Deadline cannot exceed exam global end time
        server_deadline = min(scheduled_deadline, exam_end)

        attempt = ExaminationAttempt(
            examination_id=exam.id,
            student_id=student_id,
            started_at=now,
            server_deadline=server_deadline,
            status="in_progress",
            ip_address=client_ip
        )
        db.add(attempt)
        db.commit()
        db.refresh(attempt)

    # Build sanitized question list (no correct_option, no explanation)
    deadline = attempt.server_deadline if attempt.server_deadline.tzinfo else attempt.server_deadline.replace(tzinfo=timezone.utc)
    remaining_secs = max(0, int((deadline - now).total_seconds()))

    questions_list = []
    for eq in exam.exam_questions:
        q = eq.question
        if not q.is_active:
            continue
        questions_list.append(
            QuestionStudentResponse(
                id=q.id,
                question_text=q.question_text,
                option_a=q.option_a,
                option_b=q.option_b,
                option_c=q.option_c,
                option_d=q.option_d,
                marks=eq.marks,
                negative_marks=eq.negative_marks,
                difficulty=q.difficulty,
                topic_name=q.topic.name if q.topic else None,
                question_order=eq.question_order
            )
        )

    # Map saved answers
    saved_answers: Dict[int, SavedAnswerInfo] = {}
    for ans in attempt.answers:
        saved_answers[ans.question_id] = SavedAnswerInfo(
            question_id=ans.question_id,
            selected_option=ans.selected_option,
            is_marked_for_review=ans.is_marked_for_review,
            answered_at=ans.answered_at
        )

    return ExamStartResponse(
        attempt_id=attempt.id,
        examination_id=exam.id,
        examination_title=exam.title,
        examination_code=exam.code,
        started_at=attempt.started_at,
        server_deadline=attempt.server_deadline,
        server_current_time=now,
        remaining_seconds=remaining_secs,
        status=attempt.status,
        total_questions=len(questions_list),
        duration_minutes=exam.duration_minutes,
        questions=questions_list,
        saved_answers=saved_answers
    )


def save_answer(
    db: Session,
    attempt_id: int,
    student_id: int,
    answer_in: SaveAnswerRequest
) -> SaveAnswerResponse:
    """
    Saves or clears an answer for a question during an active exam attempt.
    Enforces server deadline and session ownership.
    """
    now = datetime.now(timezone.utc)

    attempt = db.query(ExaminationAttempt).filter(
        ExaminationAttempt.id == attempt_id,
        ExaminationAttempt.student_id == student_id
    ).first()

    if not attempt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Examination attempt not found.")

    if attempt.status != "in_progress":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot save answer. Attempt status is already '{attempt.status}'."
        )

    # Check deadline
    deadline = attempt.server_deadline if attempt.server_deadline.tzinfo else attempt.server_deadline.replace(tzinfo=timezone.utc)
    if now > deadline:
        attempt.status = "timed_out"
        attempt.submitted_at = now
        db.commit()
        evaluate_attempt(db, attempt)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Examination time has expired. The session has been auto-submitted."
        )

    # Upsert answer
    answer = db.query(StudentAnswer).filter(
        StudentAnswer.attempt_id == attempt.id,
        StudentAnswer.question_id == answer_in.question_id
    ).first()

    if answer:
        answer.selected_option = answer_in.selected_option
        answer.is_marked_for_review = answer_in.is_marked_for_review
        answer.answered_at = now
    else:
        answer = StudentAnswer(
            attempt_id=attempt.id,
            question_id=answer_in.question_id,
            selected_option=answer_in.selected_option,
            is_marked_for_review=answer_in.is_marked_for_review,
            answered_at=now
        )
        db.add(answer)

    db.commit()
    remaining_secs = max(0, int((deadline - now).total_seconds()))

    return SaveAnswerResponse(
        status="saved",
        question_id=answer_in.question_id,
        selected_option=answer_in.selected_option,
        is_marked_for_review=answer_in.is_marked_for_review,
        remaining_seconds=remaining_secs
    )


def submit_exam(
    db: Session,
    attempt_id: int,
    student_id: int,
    is_timeout: bool = False
) -> ExamSubmitResponse:
    """
    Submits the examination session and initiates immediate server-side grading.
    Guaranteed idempotent.
    """
    now = datetime.now(timezone.utc)

    attempt = db.query(ExaminationAttempt).filter(
        ExaminationAttempt.id == attempt_id,
        ExaminationAttempt.student_id == student_id
    ).first()

    if not attempt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Examination attempt not found.")

    if attempt.status in ["submitted", "timed_out"]:
        # Idempotent response
        result = attempt.result
        can_view, _ = is_result_viewable(attempt.examination, is_admin=False)
        return ExamSubmitResponse(
            status=attempt.status,
            attempt_id=attempt.id,
            submitted_at=attempt.submitted_at or now,
            message="Examination was previously submitted.",
            result_available=can_view and result is not None,
            result_id=result.id if result else None
        )

    # Check if time expired
    deadline = attempt.server_deadline if attempt.server_deadline.tzinfo else attempt.server_deadline.replace(tzinfo=timezone.utc)
    if is_timeout or now > deadline:
        attempt.status = "timed_out"
    else:
        attempt.status = "submitted"

    attempt.submitted_at = now
    db.commit()

    # Grade attempt immediately
    result = evaluate_attempt(db, attempt)

    can_view, _ = is_result_viewable(attempt.examination, is_admin=False)

    return ExamSubmitResponse(
        status=attempt.status,
        attempt_id=attempt.id,
        submitted_at=now,
        message="Examination submitted and evaluated successfully.",
        result_available=can_view,
        result_id=result.id
    )


def sweep_expired_attempts(db: Session) -> int:
    """
    Finds all 'in_progress' attempts that have surpassed their server deadline,
    automatically marks them as 'timed_out', commits and evaluates them.
    Returns the count of swept attempts.
    """
    now = datetime.now(timezone.utc)
    in_progress_attempts = db.query(ExaminationAttempt).filter(
        ExaminationAttempt.status == "in_progress"
    ).all()

    count = 0
    for att in in_progress_attempts:
        dl = att.server_deadline if att.server_deadline.tzinfo else att.server_deadline.replace(tzinfo=timezone.utc)
        if now > dl:
            try:
                att.status = "timed_out"
                att.submitted_at = now
                db.commit()
                evaluate_attempt(db, att)
                count += 1
            except Exception:
                db.rollback()

    return count
