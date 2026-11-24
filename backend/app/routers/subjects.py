from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.dependencies.auth import require_admin
from app.models.user import User
from app.models.subject import Subject
from app.schemas.subject import SubjectCreate, SubjectUpdate, SubjectResponse

router = APIRouter(prefix="/subjects", tags=["Subjects"])


@router.post("/", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED, summary="Create subject (Admin only)")
def create_subject(
    subject_in: SubjectCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    code = subject_in.code.strip().upper()
    if db.query(Subject).filter(Subject.code == code).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Subject with code '{code}' already exists."
        )

    subject = Subject(
        name=subject_in.name.strip(),
        code=code,
        description=subject_in.description.strip() if subject_in.description else None,
        category_id=subject_in.category_id
    )
    db.add(subject)
    db.commit()
    db.refresh(subject)

    return SubjectResponse(
        id=subject.id,
        name=subject.name,
        code=subject.code,
        description=subject.description,
        category_id=subject.category_id,
        category_name=subject.category.name if subject.category else None,
        created_at=subject.created_at
    )


@router.get("/", response_model=List[SubjectResponse], summary="List all subjects")
def list_subjects(
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    db: Session = Depends(get_db)
):
    query = db.query(Subject)
    if category_id is not None:
        query = query.filter(Subject.category_id == category_id)

    subjects = query.order_by(Subject.name.asc()).all()
    return [
        SubjectResponse(
            id=s.id,
            name=s.name,
            code=s.code,
            description=s.description,
            category_id=s.category_id,
            category_name=s.category.name if s.category else None,
            created_at=s.created_at
        )
        for s in subjects
    ]


@router.get("/{subject_id}", response_model=SubjectResponse, summary="Get subject by ID")
def get_subject(subject_id: int, db: Session = Depends(get_db)):
    s = db.query(Subject).filter(Subject.id == subject_id).first()
    if not s:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found.")
    return SubjectResponse(
        id=s.id,
        name=s.name,
        code=s.code,
        description=s.description,
        category_id=s.category_id,
        category_name=s.category.name if s.category else None,
        created_at=s.created_at
    )


@router.put("/{subject_id}", response_model=SubjectResponse, summary="Update subject (Admin only)")
def update_subject(
    subject_id: int,
    subject_update: SubjectUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    s = db.query(Subject).filter(Subject.id == subject_id).first()
    if not s:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found.")

    if subject_update.code is not None:
        code = subject_update.code.strip().upper()
        existing = db.query(Subject).filter(Subject.code == code, Subject.id != subject_id).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Subject code '{code}' already taken.")
        s.code = code

    if subject_update.name is not None:
        s.name = subject_update.name.strip()
    if subject_update.description is not None:
        s.description = subject_update.description.strip()
    if subject_update.category_id is not None:
        s.category_id = subject_update.category_id

    db.commit()
    db.refresh(s)

    return SubjectResponse(
        id=s.id,
        name=s.name,
        code=s.code,
        description=s.description,
        category_id=s.category_id,
        category_name=s.category.name if s.category else None,
        created_at=s.created_at
    )


@router.delete("/{subject_id}", summary="Delete subject (Admin only)")
def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    s = db.query(Subject).filter(Subject.id == subject_id).first()
    if not s:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found.")
    db.delete(s)
    db.commit()
    return {"message": f"Subject ID {subject_id} deleted successfully."}
