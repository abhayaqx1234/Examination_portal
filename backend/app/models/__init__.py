"""SQLAlchemy models registry."""
from app.database import Base
from app.models.user import User
from app.models.student import Student
from app.models.category import Category
from app.models.subject import Subject
from app.models.question import Question
from app.models.examination import Examination, ExaminationQuestion
from app.models.attempt import ExaminationAttempt, StudentAnswer
from app.models.result import Result

__all__ = [
    "Base",
    "User",
    "Student",
    "Category",
    "Subject",
    "Question",
    "Examination",
    "ExaminationQuestion",
    "ExaminationAttempt",
    "StudentAnswer",
    "Result",
]
