from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.dependencies.auth import require_admin
from app.models.user import User
from app.schemas.question import (
    QuestionCreate,
    QuestionUpdate,
    QuestionAdminResponse,
    QuestionListResponse,
    ImportOnlineRequest
)
from app.services import question_service, importer_service

router = APIRouter(prefix="/questions", tags=["Question Bank Management"])


@router.post("/", response_model=QuestionAdminResponse, status_code=status.HTTP_201_CREATED, summary="Create a new question (Admin only)")
def create_question(
    question_in: QuestionCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Creates a new multiple-choice question in the central question bank.
    """
    q = question_service.create_question(db, question_in, creator_id=admin.id)
    return question_service.get_question_by_id(db, q.id)


@router.get("/", response_model=QuestionListResponse, summary="List & filter questions (Admin only)")
def list_questions(
    subject_id: Optional[int] = Query(None, description="Filter by subject ID"),
    topic_id: Optional[int] = Query(None, description="Filter by topic ID"),
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    difficulty: Optional[str] = Query(None, description="Filter by difficulty (easy, medium, hard)"),
    search: Optional[str] = Query(None, description="Search keyword in question text"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Retrieves questions with multi-criteria filtering and pagination.
    """
    questions, total = question_service.get_questions(
        db,
        subject_id=subject_id,
        topic_id=topic_id,
        category_id=category_id,
        difficulty=difficulty,
        search=search,
        is_active=is_active,
        skip=skip,
        limit=limit
    )
    return QuestionListResponse(total=total, questions=questions)


@router.get("/{question_id}", response_model=QuestionAdminResponse, summary="Get question details (Admin only)")
def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Retrieves complete question record including correct answer and explanation.
    """
    return question_service.get_question_by_id(db, question_id)


@router.put("/{question_id}", response_model=QuestionAdminResponse, summary="Update question (Admin only)")
def update_question(
    question_id: int,
    question_update: QuestionUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Updates an existing question in the bank.
    """
    return question_service.update_question(db, question_id, question_update)


@router.delete("/{question_id}", summary="Delete question (Admin only)")
def delete_question(
    question_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Deletes or deactivates a question from the bank.
    """
    return question_service.delete_question(db, question_id)


@router.post("/import-online", summary="Import questions directly from online question bank (Admin only)")
def import_online(
    payload: ImportOnlineRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """
    Crawls and automatically imports questions from ExamSIDE topic into question bank.
    """
    count, imported = importer_service.fetch_and_import_examside_questions(
        db,
        subject_id=payload.subject_id,
        topic_url_or_path=payload.topic_url_or_path,
        max_questions=payload.max_questions,
        creator_id=admin.id
    )
    return {
        "imported_count": count,
        "questions": imported,
        "message": f"Successfully imported {count} verified questions into the Question Bank!"
    }
