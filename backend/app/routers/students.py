from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.dependencies.auth import require_admin, get_current_user
from app.models.user import User
from app.schemas.student import StudentCreate, StudentUpdate, StudentResponse, StudentListResponse
from app.services import student_service

router = APIRouter(prefix="/students", tags=["Student Management"])


@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED, summary="Create a new student (Admin only)")
def create_student(
    student_in: StudentCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Creates a new student account with student role and profile.
    Requires administrator authentication.
    """
    student = student_service.create_student(db, student_in)
    return student_service.get_student_by_id(db, student.id)


@router.get("/", response_model=StudentListResponse, summary="List and search students (Admin only)")
def list_students(
    search: Optional[str] = Query(None, description="Search by name, student ID, username, email or department"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Retrieves a paginated list of students with optional search and active status filter.
    """
    students, total = student_service.get_students(
        db, search=search, is_active=is_active, skip=skip, limit=limit
    )
    return StudentListResponse(total=total, students=students)


@router.get("/me", response_model=StudentResponse, summary="Get own student profile (Student only)")
def get_own_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieves the currently authenticated student's profile.
    """
    if current_user.role != "student" or not current_user.student_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student profile not found."
        )
    return student_service.get_student_by_id(db, current_user.student_profile.id)


@router.get("/{student_id}", response_model=StudentResponse, summary="Get student by ID (Admin only)")
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Retrieves full details of a single student by primary key ID.
    """
    return student_service.get_student_by_id(db, student_id)


@router.put("/{student_id}", response_model=StudentResponse, summary="Update student details (Admin only)")
def update_student(
    student_id: int,
    student_update: StudentUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Updates student information and account status.
    """
    return student_service.update_student(db, student_id, student_update)


@router.delete("/{student_id}", summary="Deactivate or delete student (Admin only)")
def delete_student(
    student_id: int,
    hard_delete: bool = Query(False, description="If True, permanently deletes the record"),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Deactivates (soft-delete) or permanently deletes a student record.
    """
    return student_service.delete_or_deactivate_student(db, student_id, hard_delete=hard_delete)
