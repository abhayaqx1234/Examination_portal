from typing import Optional, List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.dependencies.auth import require_admin, require_student
from app.models.user import User
from app.schemas.examination import (
    ExaminationCreate,
    ExaminationUpdate,
    ExaminationAdminResponse,
    ExaminationStudentCard
)
from app.schemas.assignment import ExamAssignRequest, ExamAssignmentResponse
from app.services import exam_service

router = APIRouter(prefix="/examinations", tags=["Examination Management"])


@router.post("/", response_model=ExaminationAdminResponse, status_code=status.HTTP_201_CREATED, summary="Create examination (Admin only)")
def create_examination(
    exam_in: ExaminationCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Creates a new examination and optionally associates questions from question bank.
    """
    exam = exam_service.create_examination(db, exam_in, creator_id=admin.id)
    return exam_service.get_examination_by_id(db, exam.id)


@router.get("/", summary="List all examinations (Admin only)")
def list_examinations(
    subject_id: Optional[int] = Query(None),
    category_id: Optional[int] = Query(None),
    is_active: Optional[bool] = Query(None),
    is_published: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Retrieves examinations with filtering and pagination for administrators.
    """
    exams, total = exam_service.get_examinations(
        db,
        subject_id=subject_id,
        category_id=category_id,
        is_active=is_active,
        is_published=is_published,
        search=search,
        skip=skip,
        limit=limit
    )
    return {"total": total, "examinations": exams}


@router.get("/available", response_model=List[ExaminationStudentCard], summary="List available examinations for students")
def list_student_available_exams(
    db: Session = Depends(get_db),
    student_user: User = Depends(require_student)
):
    """
    Retrieves all published active examinations for the student along with their attempt status.
    """
    return exam_service.get_student_available_exams(db, student_user.student_profile.id)


@router.get("/{exam_id}", response_model=ExaminationAdminResponse, summary="Get examination details (Admin only)")
def get_examination(
    exam_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Retrieves complete examination details and assigned questions.
    """
    return exam_service.get_examination_by_id(db, exam_id)


@router.put("/{exam_id}", response_model=ExaminationAdminResponse, summary="Update examination (Admin only)")
def update_examination(
    exam_id: int,
    exam_update: ExaminationUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Updates examination parameters and question assignments.
    """
    return exam_service.update_examination(db, exam_id, exam_update)


@router.post("/{exam_id}/publish", summary="Publish examination (Admin only)")
def publish_examination(
    exam_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Validates examination readiness and publishes it for students.
    """
    return exam_service.publish_examination(db, exam_id)


@router.delete("/{exam_id}", summary="Delete or deactivate examination (Admin only)")
def delete_examination(
    exam_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Deletes examination or deactivates it if student attempts exist.
    """
    return exam_service.delete_examination(db, exam_id)


@router.post("/{exam_id}/assign", summary="Assign students to examination (Admin only)")
def assign_students(
    exam_id: int,
    assignment_in: ExamAssignRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Assigns one or more students to a specific examination.
    """
    count = exam_service.assign_students_to_exam(db, exam_id, assignment_in.student_ids)
    return {"message": f"Successfully enrolled {count} student(s) to examination ID {exam_id}."}


@router.get("/{exam_id}/assignments", response_model=List[ExamAssignmentResponse], summary="List assigned students (Admin only)")
def list_exam_assignments(
    exam_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Lists all students explicitly assigned to an examination.
    """
    return exam_service.get_exam_assignments(db, exam_id)


@router.delete("/{exam_id}/assign/{student_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Remove student assignment (Admin only)")
def unassign_student(
    exam_id: int,
    student_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Removes a student assignment from an examination.
    """
    exam_service.unassign_student_from_exam(db, exam_id, student_id)
    return None
