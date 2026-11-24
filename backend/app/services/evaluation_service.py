from datetime import datetime, timezone
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status
from app.models.attempt import ExaminationAttempt
from app.models.result import Result
from app.models.examination import Examination
from app.models.student import Student
from app.schemas.result import ResultResponse, QuestionResultDetail, ExamResultsSummary


def evaluate_attempt(db: Session, attempt: ExaminationAttempt) -> Result:
    """
    Evaluates an examination attempt by grading student answers against the question bank.
    Calculates total marks, obtained marks, positive/negative marking, pass/fail status.
    Idempotent: returns existing result if already evaluated.
    """
    existing_result = db.query(Result).filter(Result.attempt_id == attempt.id).first()
    if existing_result:
        return existing_result

    exam = attempt.examination
    exam_questions = exam.exam_questions
    student_answers = attempt.answers

    # Map student answers by question_id
    answers_map = {ans.question_id: ans.selected_option for ans in student_answers if ans.selected_option}

    total_questions = len(exam_questions)
    attempted_questions = 0
    correct_answers = 0
    incorrect_answers = 0
    unattempted_questions = 0
    total_marks = 0.0
    obtained_marks = 0.0

    for eq in exam_questions:
        q = eq.question
        total_marks += eq.marks
        selected = answers_map.get(q.id)

        if not selected:
            unattempted_questions += 1
        else:
            attempted_questions += 1
            if selected.strip().upper() == q.correct_option.strip().upper():
                correct_answers += 1
                obtained_marks += eq.marks
            else:
                incorrect_answers += 1
                obtained_marks -= eq.negative_marks

    # Round obtained marks and floor at 0.0 to prevent negative final score
    obtained_marks = max(0.0, round(obtained_marks, 2))
    total_marks = round(total_marks, 2)

    percentage = round((obtained_marks / total_marks * 100), 2) if total_marks > 0 else 0.0
    is_passed = percentage >= exam.pass_percentage

    result = Result(
        attempt_id=attempt.id,
        examination_id=exam.id,
        student_id=attempt.student_id,
        total_questions=total_questions,
        attempted_questions=attempted_questions,
        correct_answers=correct_answers,
        incorrect_answers=incorrect_answers,
        unattempted_questions=unattempted_questions,
        total_marks=total_marks,
        obtained_marks=obtained_marks,
        percentage=percentage,
        is_passed=is_passed,
        evaluated_at=datetime.now(timezone.utc)
    )

    db.add(result)
    db.commit()
    db.refresh(result)
    return result


def is_result_viewable(exam: Examination, is_admin: bool = False) -> Tuple[bool, str]:
    """Determines whether students are allowed to view examination results based on policy."""
    if is_admin:
        return True, "Authorized"

    now = datetime.now(timezone.utc)
    end = exam.end_time if exam.end_time.tzinfo else exam.end_time.replace(tzinfo=timezone.utc)

    if exam.result_release_policy == "immediate":
        return True, "Immediate result release permitted."
    elif exam.result_release_policy == "after_exam_end":
        if now >= end:
            return True, "Examination window has concluded."
        return False, "Results will be available once the examination window closes."
    elif exam.result_release_policy == "manual":
        return False, "Results will be published following administrative review."
    
    return True, ""


def format_result_response(
    db: Session,
    result: Result,
    include_questions: bool = True,
    is_admin: bool = False
) -> ResultResponse:
    """Formats Result entity into response model with optional question breakdown."""
    attempt = result.attempt
    exam = result.examination
    student = result.student

    can_view, message = is_result_viewable(exam, is_admin=is_admin)

    question_breakdown = None
    if include_questions and can_view:
        question_breakdown = []
        answers_map = {ans.question_id: ans.selected_option for ans in attempt.answers}

        for eq in exam.exam_questions:
            q = eq.question
            selected = answers_map.get(q.id)
            is_correct = None
            marks_awarded = 0.0

            if selected:
                if selected.strip().upper() == q.correct_option.strip().upper():
                    is_correct = True
                    marks_awarded = eq.marks
                else:
                    is_correct = False
                    marks_awarded = -eq.negative_marks

            question_breakdown.append(
                QuestionResultDetail(
                    question_id=q.id,
                    question_text=q.question_text,
                    option_a=q.option_a,
                    option_b=q.option_b,
                    option_c=q.option_c,
                    option_d=q.option_d,
                    selected_option=selected,
                    correct_option=q.correct_option if can_view else None,
                    explanation=q.explanation if can_view else None,
                    marks_awarded=marks_awarded,
                    is_correct=is_correct,
                    difficulty=q.difficulty
                )
            )

    return ResultResponse(
        id=result.id,
        attempt_id=result.attempt_id,
        examination_id=result.examination_id,
        examination_title=exam.title,
        examination_code=exam.code,
        student_id=student.id,
        student_name=student.full_name,
        student_roll_no=student.student_id,
        total_questions=result.total_questions,
        attempted_questions=result.attempted_questions,
        correct_answers=result.correct_answers if can_view else 0,
        incorrect_answers=result.incorrect_answers if can_view else 0,
        unattempted_questions=result.unattempted_questions,
        total_marks=result.total_marks,
        obtained_marks=result.obtained_marks if can_view else 0.0,
        percentage=result.percentage if can_view else 0.0,
        pass_percentage=exam.pass_percentage,
        is_passed=result.is_passed if can_view else False,
        status="PASSED" if result.is_passed else "FAILED",
        evaluated_at=result.evaluated_at,
        can_view_answers=can_view,
        message=message if not can_view else None,
        question_breakdown=question_breakdown
    )


def get_exam_results_summary(db: Session, exam_id: int) -> ExamResultsSummary:
    """Generates comprehensive result analytics for administrators."""
    exam = db.query(Examination).filter(Examination.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Examination not found.")

    results = db.query(Result).filter(Result.examination_id == exam_id).all()
    total_attempts = len(results)

    if total_attempts == 0:
        return ExamResultsSummary(
            examination_id=exam.id,
            examination_title=exam.title,
            total_attempts=0,
            total_passed=0,
            total_failed=0,
            pass_percentage=0.0,
            average_score=0.0,
            highest_score=0.0,
            lowest_score=0.0,
            results=[]
        )

    passed_count = sum(1 for r in results if r.is_passed)
    failed_count = total_attempts - passed_count
    pass_pct = round((passed_count / total_attempts) * 100, 2)
    scores = [r.obtained_marks for r in results]
    avg_score = round(sum(scores) / total_attempts, 2)
    max_score = max(scores)
    min_score = min(scores)

    formatted_results = [format_result_response(db, r, include_questions=False, is_admin=True) for r in results]

    return ExamResultsSummary(
        examination_id=exam.id,
        examination_title=exam.title,
        total_attempts=total_attempts,
        total_passed=passed_count,
        total_failed=failed_count,
        pass_percentage=pass_pct,
        average_score=avg_score,
        highest_score=max_score,
        lowest_score=min_score,
        results=formatted_results
    )
