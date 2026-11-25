from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_
from fastapi import HTTPException, status
from app.models.question import Question
from app.models.subject import Subject
from app.models.category import Category
from app.schemas.question import QuestionCreate, QuestionUpdate, QuestionAdminResponse


def create_question(db: Session, question_in: QuestionCreate, creator_id: int) -> Question:
    """Creates a new multiple-choice question in the question bank."""
    # Verify subject exists
    subject = db.query(Subject).filter(Subject.id == question_in.subject_id).first()
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subject with ID {question_in.subject_id} not found."
        )

    # Derive category from subject if not provided
    category_id = question_in.category_id or subject.category_id

    question = Question(
        subject_id=question_in.subject_id,
        topic_id=question_in.topic_id,
        category_id=category_id,
        question_text=question_in.question_text.strip(),
        option_a=question_in.option_a.strip(),
        option_b=question_in.option_b.strip(),
        option_c=question_in.option_c.strip(),
        option_d=question_in.option_d.strip(),
        correct_option=question_in.correct_option,
        explanation=question_in.explanation.strip() if question_in.explanation else None,
        marks=question_in.marks,
        negative_marks=question_in.negative_marks,
        difficulty=question_in.difficulty,
        is_active=True,
        created_by=creator_id
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    return question


def get_questions(
    db: Session,
    subject_id: Optional[int] = None,
    topic_id: Optional[int] = None,
    category_id: Optional[int] = None,
    difficulty: Optional[str] = None,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50
) -> Tuple[List[QuestionAdminResponse], int]:
    """Retrieves filtered and paginated questions from the question bank."""
    query = db.query(Question)

    if subject_id is not None:
        query = query.filter(Question.subject_id == subject_id)
    if topic_id is not None:
        query = query.filter(Question.topic_id == topic_id)
    if category_id is not None:
        query = query.filter(Question.category_id == category_id)
    if difficulty is not None:
        query = query.filter(Question.difficulty == difficulty.lower())
    if is_active is not None:
        query = query.filter(Question.is_active == is_active)
    if search:
        search_filter = f"%{search.strip()}%"
        query = query.filter(Question.question_text.ilike(search_filter))

    total = query.count()
    records = query.order_by(Question.id.desc()).offset(skip).limit(limit).all()

    items = []
    for q in records:
        items.append(
            QuestionAdminResponse(
                id=q.id,
                subject_id=q.subject_id,
                topic_id=q.topic_id,
                category_id=q.category_id,
                question_text=q.question_text,
                option_a=q.option_a,
                option_b=q.option_b,
                option_c=q.option_c,
                option_d=q.option_d,
                correct_option=q.correct_option,
                explanation=q.explanation,
                marks=q.marks,
                negative_marks=q.negative_marks,
                difficulty=q.difficulty,
                is_active=q.is_active,
                subject_name=q.subject.name if q.subject else None,
                topic_name=q.topic.name if q.topic else None,
                category_name=q.category.name if q.category else None,
                created_at=q.created_at,
                updated_at=q.updated_at
            )
        )

    return items, total


def get_question_by_id(db: Session, question_id: int) -> QuestionAdminResponse:
    """Retrieves a single question by ID with full metadata."""
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Question ID {question_id} not found.")

    return QuestionAdminResponse(
        id=q.id,
        subject_id=q.subject_id,
        topic_id=q.topic_id,
        category_id=q.category_id,
        question_text=q.question_text,
        option_a=q.option_a,
        option_b=q.option_b,
        option_c=q.option_c,
        option_d=q.option_d,
        correct_option=q.correct_option,
        explanation=q.explanation,
        marks=q.marks,
        negative_marks=q.negative_marks,
        difficulty=q.difficulty,
        is_active=q.is_active,
        subject_name=q.subject.name if q.subject else None,
        topic_name=q.topic.name if q.topic else None,
        category_name=q.category.name if q.category else None,
        created_at=q.created_at,
        updated_at=q.updated_at
    )


def update_question(db: Session, question_id: int, question_update: QuestionUpdate) -> QuestionAdminResponse:
    """Updates an existing question with protections against modifying attempted exams."""
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Question ID {question_id} not found.")

    # Guard: check if question is used in any examination that already has attempts
    has_attempts = any(len(eq.examination.attempts) > 0 for eq in q.examination_links)
    if has_attempts:
        sensitive_modifications = any([
            question_update.option_a is not None and question_update.option_a.strip() != q.option_a,
            question_update.option_b is not None and question_update.option_b.strip() != q.option_b,
            question_update.option_c is not None and question_update.option_c.strip() != q.option_c,
            question_update.option_d is not None and question_update.option_d.strip() != q.option_d,
            question_update.correct_option is not None and question_update.correct_option != q.correct_option,
            question_update.marks is not None and question_update.marks != q.marks,
            question_update.negative_marks is not None and question_update.negative_marks != q.negative_marks
        ])
        if sensitive_modifications:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot modify options, correct answer, or marks because this question is linked to examinations that have already been attempted."
            )

    if question_update.subject_id is not None:
        subject = db.query(Subject).filter(Subject.id == question_update.subject_id).first()
        if not subject:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found.")
        q.subject_id = question_update.subject_id

    if question_update.topic_id is not None:
        q.topic_id = question_update.topic_id

    if question_update.category_id is not None:
        q.category_id = question_update.category_id

    if question_update.question_text is not None:
        q.question_text = question_update.question_text.strip()
    if question_update.option_a is not None:
        q.option_a = question_update.option_a.strip()
    if question_update.option_b is not None:
        q.option_b = question_update.option_b.strip()
    if question_update.option_c is not None:
        q.option_c = question_update.option_c.strip()
    if question_update.option_d is not None:
        q.option_d = question_update.option_d.strip()
    if question_update.correct_option is not None:
        q.correct_option = question_update.correct_option
    if question_update.explanation is not None:
        q.explanation = question_update.explanation.strip()
    if question_update.marks is not None:
        q.marks = question_update.marks
    if question_update.negative_marks is not None:
        q.negative_marks = question_update.negative_marks
    if question_update.difficulty is not None:
        q.difficulty = question_update.difficulty
    if question_update.is_active is not None:
        q.is_active = question_update.is_active

    db.commit()
    db.refresh(q)
    return get_question_by_id(db, question_id)


def delete_question(db: Session, question_id: int) -> dict:
    """Deletes or deactivates a question with attempt protections."""
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Question ID {question_id} not found.")

    # Guard: if linked to examinations with attempts, reject deletion
    has_attempts = any(len(eq.examination.attempts) > 0 for eq in q.examination_links)
    if has_attempts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete question ID {question_id}: it is part of examinations that already have student attempts."
        )

    # If linked to examination_questions without attempts, deactivate rather than hard delete
    if q.examination_links:
        q.is_active = False
        db.commit()
        return {"message": f"Question ID {question_id} is linked to exams and has been deactivated."}

    db.delete(q)
    db.commit()
    return {"message": f"Question ID {question_id} deleted successfully."}
