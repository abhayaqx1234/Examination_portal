from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.dependencies.auth import get_current_user, require_admin, require_student
from app.models.user import User
from app.models.student import Student
from app.models.question import Question
from app.models.examination import Examination
from app.models.attempt import ExaminationAttempt
from app.models.result import Result
from app.schemas.result import ResultResponse, ExamResultsSummary
from app.services import evaluation_service

router = APIRouter(prefix="/results", tags=["Results & Analytics"])


@router.get("/my", response_model=List[ResultResponse], summary="Get student performance history (Student only)")
def get_student_history(
    db: Session = Depends(get_db),
    student_user: User = Depends(require_student)
):
    """
    Returns all examination results attempted by the authenticated student.
    """
    student_id = student_user.student_profile.id
    results = db.query(Result).filter(Result.student_id == student_id).order_by(Result.evaluated_at.desc()).all()
    return [evaluation_service.format_result_response(db, r, include_questions=False, is_admin=False) for r in results]


@router.get("/admin/dashboard-stats", summary="Get global dashboard analytics (Admin only)")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Aggregates high-level metrics for the administrator dashboard.
    """
    total_students = db.query(Student).count()
    total_questions = db.query(Question).count()
    total_exams = db.query(Examination).count()
    active_exams = db.query(Examination).filter(Examination.is_active == True, Examination.is_published == True).count()
    total_attempts = db.query(ExaminationAttempt).filter(ExaminationAttempt.status.in_(["submitted", "timed_out"])).count()
    
    results = db.query(Result).all()
    passed_attempts = sum(1 for r in results if r.is_passed)
    pass_rate = round((passed_attempts / len(results) * 100), 2) if results else 0.0

    return {
        "total_students": total_students,
        "total_questions": total_questions,
        "total_examinations": total_exams,
        "active_examinations": active_exams,
        "completed_examinations": total_attempts,
        "overall_pass_rate": pass_rate
    }


@router.get("/exam/{exam_id}/summary", response_model=ExamResultsSummary, summary="Get exam-wise analytics report (Admin only)")
def get_exam_summary(
    exam_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Returns full result statistics and candidate breakdown for a specific examination.
    """
    return evaluation_service.get_exam_results_summary(db, exam_id)


@router.get("/{result_id}", response_model=ResultResponse, summary="Get individual result details")
def get_result_by_id(
    result_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieves detailed result breakdown. Students can only view their own results
    subject to exam result release policy. Administrators can view any result.
    """
    result = db.query(Result).filter(Result.id == result_id).first()
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Result not found.")

    is_admin = current_user.role == "admin"
    if not is_admin:
        if not current_user.student_profile or result.student_id != current_user.student_profile.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to this result record.")

    return evaluation_service.format_result_response(db, result, include_questions=True, is_admin=is_admin)
