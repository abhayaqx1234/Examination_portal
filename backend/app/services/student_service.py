from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_
from fastapi import HTTPException, status
from app.models.user import User
from app.models.student import Student
from app.schemas.student import StudentCreate, StudentUpdate
from app.utils.security import hash_password


def create_student(db: Session, student_in: StudentCreate) -> Student:
    """Creates a new user with student role and an associated student profile."""
    # Check for duplicate username
    if db.query(User).filter(User.username == student_in.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Username '{student_in.username}' is already taken."
        )

    # Check for duplicate email
    if db.query(User).filter(User.email == student_in.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email '{student_in.email}' is already registered."
        )

    # Check for duplicate student_id (roll number)
    if db.query(Student).filter(Student.student_id == student_in.student_id).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Student ID '{student_in.student_id}' is already registered."
        )

    try:
        user = User(
            username=student_in.username.strip(),
            email=student_in.email.strip().lower(),
            hashed_password=hash_password(student_in.password),
            role="student",
            is_active=True
        )
        db.add(user)
        db.flush()  # Obtain user.id

        student = Student(
            user_id=user.id,
            student_id=student_in.student_id.strip(),
            full_name=student_in.full_name.strip(),
            phone=student_in.phone.strip() if student_in.phone else None,
            department=student_in.department.strip() if student_in.department else None
        )
        db.add(student)
        db.commit()
        db.refresh(student)
        return student
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create student: {str(exc)}"
        )


def get_students(
    db: Session,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50
) -> Tuple[List[dict], int]:
    """Retrieves paginated list of students with optional search query and active filter."""
    query = db.query(Student).join(User, Student.user_id == User.id)

    if search:
        search_filter = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Student.full_name.ilike(search_filter),
                Student.student_id.ilike(search_filter),
                User.username.ilike(search_filter),
                User.email.ilike(search_filter),
                Student.department.ilike(search_filter)
            )
        )

    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    total = query.count()
    students_records = query.order_by(Student.id.desc()).offset(skip).limit(limit).all()

    results = []
    for s in students_records:
        results.append({
            "id": s.id,
            "user_id": s.user.id,
            "username": s.user.username,
            "email": s.user.email,
            "student_id": s.student_id,
            "full_name": s.full_name,
            "phone": s.phone,
            "department": s.department,
            "is_active": s.user.is_active,
            "created_at": s.created_at
        })

    return results, total


def get_student_by_id(db: Session, student_id: int) -> dict:
    """Retrieves a single student by primary key."""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with ID {student_id} not found."
        )
    return {
        "id": student.id,
        "user_id": student.user.id,
        "username": student.user.username,
        "email": student.user.email,
        "student_id": student.student_id,
        "full_name": student.full_name,
        "phone": student.phone,
        "department": student.department,
        "is_active": student.user.is_active,
        "created_at": student.created_at
    }


def update_student(db: Session, student_id: int, student_update: StudentUpdate) -> dict:
    """Updates student profile and linked user account details."""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with ID {student_id} not found."
        )

    user = student.user

    if student_update.full_name is not None:
        student.full_name = student_update.full_name.strip()
    if student_update.phone is not None:
        student.phone = student_update.phone.strip()
    if student_update.department is not None:
        student.department = student_update.department.strip()

    if student_update.email is not None:
        existing = db.query(User).filter(User.email == student_update.email, User.id != user.id).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Email '{student_update.email}' is already taken by another user."
            )
        user.email = student_update.email.strip().lower()

    if student_update.password is not None:
        user.hashed_password = hash_password(student_update.password)

    if student_update.is_active is not None:
        user.is_active = student_update.is_active

    db.commit()
    db.refresh(student)

    return {
        "id": student.id,
        "user_id": user.id,
        "username": user.username,
        "email": user.email,
        "student_id": student.student_id,
        "full_name": student.full_name,
        "phone": student.phone,
        "department": student.department,
        "is_active": user.is_active,
        "created_at": student.created_at
    }


def delete_or_deactivate_student(db: Session, student_id: int, hard_delete: bool = False) -> dict:
    """Deactivates student account by default, or performs permanent delete if requested."""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with ID {student_id} not found."
        )

    user = student.user
    if hard_delete:
        db.delete(user)  # Cascades to student
        db.commit()
        return {"message": f"Student ID {student_id} deleted permanently."}
    else:
        user.is_active = False
        db.commit()
        return {"message": f"Student ID {student_id} deactivated successfully."}
