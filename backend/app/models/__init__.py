"""SQLAlchemy models registry."""
from app.database import Base
from app.models.user import User
from app.models.student import Student
from app.models.category import Category
from app.models.subject import Subject
from app.models.topic import Topic
from app.models.question import Question
from app.models.examination import Examination, ExaminationQuestion
from app.models.assignment import ExamAssignment
from app.models.attempt import ExaminationAttempt, StudentAnswer
from app.models.result import Result
from app.models.audit_log import AuditLog

__all__ = [
    "Base",
    "User",
    "Student",
    "Category",
    "Subject",
    "Topic",
    "Question",
    "Examination",
    "ExaminationQuestion",
    "ExamAssignment",
    "ExaminationAttempt",
    "StudentAnswer",
    "Result",
    "AuditLog",
]
