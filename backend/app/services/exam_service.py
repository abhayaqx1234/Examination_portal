from typing import Optional, List, Tuple
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import or_
from fastapi import HTTPException, status
from app.models.examination import Examination, ExaminationQuestion
from app.models.question import Question
from app.models.attempt import ExaminationAttempt
from app.models.student import Student
from app.models.assignment import ExamAssignment
from app.models.subject import Subject
from app.models.category import Category
from app.schemas.examination import (
    ExaminationCreate,
    ExaminationUpdate,
    ExaminationAdminResponse,
    ExamQuestionDetail,
    ExaminationStudentCard
)
from app.schemas.assignment import ExamAssignmentResponse


def _sync_exam_questions(db: Session, exam: Examination, question_ids: List[int] = None, question_items = None):
    """Associates questions with examination, assign order and computes total_marks."""
    # Delete existing associations
    db.query(ExaminationQuestion).filter(ExaminationQuestion.examination_id == exam.id).delete()

    total_marks = 0.0
    items_to_add = []

    if question_items:
        for idx, item in enumerate(question_items, start=1):
            q = db.query(Question).filter(Question.id == item.question_id).first()
            if not q:
                continue
            marks = item.marks if item.marks is not None else q.marks
            neg_marks = item.negative_marks if item.negative_marks is not None else q.negative_marks
            order = item.question_order if item.question_order is not None else idx
            items_to_add.append(
                ExaminationQuestion(
                    examination_id=exam.id,
                    question_id=q.id,
                    marks=marks,
                    negative_marks=neg_marks,
                    question_order=order
                )
            )
            total_marks += marks
    elif question_ids:
        # Fetch questions in order
        for idx, q_id in enumerate(question_ids, start=1):
            q = db.query(Question).filter(Question.id == q_id).first()
            if not q:
                continue
            items_to_add.append(
                ExaminationQuestion(
                    examination_id=exam.id,
                    question_id=q.id,
                    marks=q.marks,
                    negative_marks=q.negative_marks,
                    question_order=idx
                )
            )
            total_marks += q.marks

    db.add_all(items_to_add)
    exam.total_marks = round(total_marks, 2)


def create_examination(db: Session, exam_in: ExaminationCreate, creator_id: int) -> Examination:
    """Creates a new examination and links specified questions."""
    code = exam_in.code.strip().upper()
    if db.query(Examination).filter(Examination.code == code).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Examination with code '{code}' already exists."
        )

    exam = Examination(
        title=exam_in.title.strip(),
        code=code,
        description=exam_in.description.strip() if exam_in.description else None,
        category_id=exam_in.category_id,
        subject_id=exam_in.subject_id,
        duration_minutes=exam_in.duration_minutes,
        pass_percentage=exam_in.pass_percentage,
        start_time=exam_in.start_time,
        end_time=exam_in.end_time,
        is_active=True,
        is_published=False,
        is_assigned_only=exam_in.is_assigned_only,
        shuffle_questions=exam_in.shuffle_questions,
        result_release_policy=exam_in.result_release_policy,
        created_by=creator_id
    )
    db.add(exam)
    db.flush()

    if exam_in.question_items or exam_in.question_ids:
        _sync_exam_questions(db, exam, exam_in.question_ids, exam_in.question_items)

    db.commit()
    db.refresh(exam)
    return exam


def get_examinations(
    db: Session,
    subject_id: Optional[int] = None,
    category_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    is_published: Optional[bool] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50
) -> Tuple[List[ExaminationAdminResponse], int]:
    """Retrieves list of examinations for administrators."""
    query = db.query(Examination)

    if subject_id is not None:
        query = query.filter(Examination.subject_id == subject_id)
    if category_id is not None:
        query = query.filter(Examination.category_id == category_id)
    if is_active is not None:
        query = query.filter(Examination.is_active == is_active)
    if is_published is not None:
        query = query.filter(Examination.is_published == is_published)
    if search:
        search_filter = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Examination.title.ilike(search_filter),
                Examination.code.ilike(search_filter)
            )
        )

    total = query.count()
    records = query.order_by(Examination.id.desc()).offset(skip).limit(limit).all()

    items = []
    for exam in records:
        items.append(
            ExaminationAdminResponse(
                id=exam.id,
                title=exam.title,
                code=exam.code,
                description=exam.description,
                category_id=exam.category_id,
                category_name=exam.category.name if exam.category else None,
                subject_id=exam.subject_id,
                subject_name=exam.subject.name if exam.subject else None,
                duration_minutes=exam.duration_minutes,
                total_marks=exam.total_marks,
                pass_percentage=exam.pass_percentage,
                start_time=exam.start_time,
                end_time=exam.end_time,
                is_active=exam.is_active,
                is_published=exam.is_published,
                is_assigned_only=exam.is_assigned_only,
                shuffle_questions=exam.shuffle_questions,
                result_release_policy=exam.result_release_policy,
                question_count=len(exam.exam_questions),
                created_at=exam.created_at,
                updated_at=exam.updated_at
            )
        )

    return items, total


def get_examination_by_id(db: Session, exam_id: int) -> ExaminationAdminResponse:
    """Retrieves complete examination details with questions."""
    exam = db.query(Examination).filter(Examination.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Examination ID {exam_id} not found.")

    question_details = []
    for eq in exam.exam_questions:
        q = eq.question
        question_details.append(
            ExamQuestionDetail(
                id=eq.id,
                question_id=q.id,
                question_text=q.question_text,
                option_a=q.option_a,
                option_b=q.option_b,
                option_c=q.option_c,
                option_d=q.option_d,
                correct_option=q.correct_option,
                marks=eq.marks,
                negative_marks=eq.negative_marks,
                question_order=eq.question_order,
                difficulty=q.difficulty
            )
        )

    return ExaminationAdminResponse(
        id=exam.id,
        title=exam.title,
        code=exam.code,
        description=exam.description,
        category_id=exam.category_id,
        category_name=exam.category.name if exam.category else None,
        subject_id=exam.subject_id,
        subject_name=exam.subject.name if exam.subject else None,
        duration_minutes=exam.duration_minutes,
        total_marks=exam.total_marks,
        pass_percentage=exam.pass_percentage,
        start_time=exam.start_time,
        end_time=exam.end_time,
        is_active=exam.is_active,
        is_published=exam.is_published,
        is_assigned_only=exam.is_assigned_only,
        shuffle_questions=exam.shuffle_questions,
        result_release_policy=exam.result_release_policy,
        question_count=len(question_details),
        questions=question_details,
        created_at=exam.created_at,
        updated_at=exam.updated_at
    )


def update_examination(db: Session, exam_id: int, exam_update: ExaminationUpdate) -> ExaminationAdminResponse:
    """Updates examination configuration and assigned questions."""
    exam = db.query(Examination).filter(Examination.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Examination ID {exam_id} not found.")

    if exam_update.code is not None:
        code = exam_update.code.strip().upper()
        existing = db.query(Examination).filter(Examination.code == code, Examination.id != exam_id).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Code '{code}' already taken.")
        exam.code = code

    if exam_update.title is not None:
        exam.title = exam_update.title.strip()
    if exam_update.description is not None:
        exam.description = exam_update.description.strip()
    if exam_update.category_id is not None:
        exam.category_id = exam_update.category_id
    if exam_update.subject_id is not None:
        exam.subject_id = exam_update.subject_id
    if exam_update.duration_minutes is not None:
        exam.duration_minutes = exam_update.duration_minutes
    if exam_update.pass_percentage is not None:
        exam.pass_percentage = exam_update.pass_percentage
    if exam_update.start_time is not None:
        exam.start_time = exam_update.start_time
    if exam_update.end_time is not None:
        exam.end_time = exam_update.end_time
    if exam_update.is_active is not None:
        exam.is_active = exam_update.is_active
    if exam_update.is_published is not None:
        exam.is_published = exam_update.is_published
    if exam_update.is_assigned_only is not None:
        exam.is_assigned_only = exam_update.is_assigned_only
    if exam_update.shuffle_questions is not None:
        exam.shuffle_questions = exam_update.shuffle_questions
    if exam_update.result_release_policy is not None:
        exam.result_release_policy = exam_update.result_release_policy

    if exam_update.question_items is not None or exam_update.question_ids is not None:
        _sync_exam_questions(db, exam, exam_update.question_ids, exam_update.question_items)

    db.commit()
    db.refresh(exam)
    return get_examination_by_id(db, exam_id)


def publish_examination(db: Session, exam_id: int) -> dict:
    """Validates exam readiness (has questions, non-zero marks) and publishes."""
    exam = db.query(Examination).filter(Examination.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Examination not found.")

    if not exam.exam_questions or len(exam.exam_questions) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot publish examination with no questions assigned. Add questions first."
        )

    if exam.total_marks <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot publish examination with total marks 0. Ensure questions have valid marks."
        )

    exam.is_published = True
    exam.is_active = True
    db.commit()
    return {"message": f"Examination '{exam.title}' published successfully.", "is_published": True}


def delete_examination(db: Session, exam_id: int) -> dict:
    """Safely deletes examination or deactivates it if student attempts already exist."""
    exam = db.query(Examination).filter(Examination.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Examination not found.")

    if exam.attempts and len(exam.attempts) > 0:
        exam.is_active = False
        exam.is_published = False
        db.commit()
        return {"message": f"Examination ID {exam_id} has existing student attempts and has been deactivated."}

    db.delete(exam)
    db.commit()
    return {"message": f"Examination ID {exam_id} deleted successfully."}


def get_student_available_exams(db: Session, student_id: int) -> List[ExaminationStudentCard]:
    """Retrieves list of active and published examinations available to a student."""
    now = datetime.now(timezone.utc)
    exams = db.query(Examination).filter(
        Examination.is_active == True,
        Examination.is_published == True
    ).order_by(Examination.start_time.asc()).all()

    cards = []
    for exam in exams:
        # If exam is restricted to assigned students only, verify enrollment
        if exam.is_assigned_only:
            is_assigned = any(a.student_id == student_id for a in exam.assignments)
            if not is_assigned:
                continue

        # Check student attempt
        attempt = db.query(ExaminationAttempt).filter(
            ExaminationAttempt.examination_id == exam.id,
            ExaminationAttempt.student_id == student_id
        ).first()

        attempt_status = attempt.status if attempt else None
        attempt_id = attempt.id if attempt else None
        result_id = attempt.result.id if (attempt and attempt.result) else None

        # Determine if currently in available window
        start = exam.start_time if exam.start_time.tzinfo else exam.start_time.replace(tzinfo=timezone.utc)
        end = exam.end_time if exam.end_time.tzinfo else exam.end_time.replace(tzinfo=timezone.utc)
        is_in_window = start <= now <= end

        cards.append(
            ExaminationStudentCard(
                id=exam.id,
                title=exam.title,
                code=exam.code,
                description=exam.description,
                category_name=exam.category.name if exam.category else None,
                subject_name=exam.subject.name if exam.subject else None,
                duration_minutes=exam.duration_minutes,
                total_marks=exam.total_marks,
                pass_percentage=exam.pass_percentage,
                start_time=exam.start_time,
                end_time=exam.end_time,
                is_assigned_only=exam.is_assigned_only,
                question_count=len(exam.exam_questions),
                is_available=is_in_window and (attempt_status is None or attempt_status == "in_progress"),
                attempt_status=attempt_status,
                attempt_id=attempt_id,
                result_id=result_id
            )
        )

    return cards


def assign_students_to_exam(db: Session, exam_id: int, student_ids: List[int]) -> int:
    """Enrolls one or more students into a specific examination."""
    exam = db.query(Examination).filter(Examination.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Examination not found.")

    count = 0
    for sid in student_ids:
        student = db.query(Student).filter(Student.id == sid).first()
        if not student:
            continue
        existing = db.query(ExamAssignment).filter(
            ExamAssignment.examination_id == exam.id,
            ExamAssignment.student_id == student.id
        ).first()
        if not existing:
            assignment = ExamAssignment(examination_id=exam.id, student_id=student.id)
            db.add(assignment)
            count += 1

    db.commit()
    return count


def unassign_student_from_exam(db: Session, exam_id: int, student_id: int) -> None:
    """Removes a student assignment from an examination."""
    assignment = db.query(ExamAssignment).filter(
        ExamAssignment.examination_id == exam_id,
        ExamAssignment.student_id == student_id
    ).first()
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student assignment not found.")
    db.delete(assignment)
    db.commit()


def get_exam_assignments(db: Session, exam_id: int) -> List[ExamAssignmentResponse]:
    """Retrieves all students assigned to an examination."""
    exam = db.query(Examination).filter(Examination.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Examination not found.")

    assignments = db.query(ExamAssignment).filter(ExamAssignment.examination_id == exam_id).all()
    results = []
    for a in assignments:
        st = a.student
        user = st.user if st else None
        results.append(
            ExamAssignmentResponse(
                id=a.id,
                examination_id=a.examination_id,
                student_id=a.student_id,
                student_name=st.full_name if st else "Unknown",
                student_email=user.email if user else "",
                student_username=user.username if user else "",
                student_id_code=st.student_id if st else "",
                assigned_at=a.assigned_at
            )
        )
    return results
