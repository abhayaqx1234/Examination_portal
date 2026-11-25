from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, UniqueConstraint, func, text
from sqlalchemy.orm import relationship
from app.database import Base


class Examination(Base):
    __tablename__ = "examinations"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    code = Column(String(50), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="SET NULL"), nullable=True)
    duration_minutes = Column(Integer, nullable=False)
    total_marks = Column(Float, default=0.0, nullable=False)
    pass_percentage = Column(Float, default=40.0, nullable=False)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_published = Column(Boolean, default=False, nullable=False)
    is_assigned_only = Column(Boolean, default=False, server_default=text('0'), nullable=False)
    shuffle_questions = Column(Boolean, default=False, nullable=False)
    result_release_policy = Column(String(20), default="immediate", nullable=False)  # 'immediate', 'after_exam_end', 'manual'
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    category = relationship("Category", back_populates="examinations")
    subject = relationship("Subject", back_populates="examinations")
    exam_questions = relationship(
        "ExaminationQuestion",
        back_populates="examination",
        cascade="all, delete-orphan",
        order_by="ExaminationQuestion.question_order"
    )
    attempts = relationship("ExaminationAttempt", back_populates="examination", cascade="all, delete-orphan")
    assignments = relationship("ExamAssignment", back_populates="examination", cascade="all, delete-orphan")
    results = relationship("Result", back_populates="examination", cascade="all, delete-orphan")


class ExaminationQuestion(Base):
    __tablename__ = "examination_questions"

    id = Column(Integer, primary_key=True, index=True)
    examination_id = Column(Integer, ForeignKey("examinations.id", ondelete="CASCADE"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("questions.id", ondelete="RESTRICT"), nullable=False, index=True)
    marks = Column(Float, nullable=False)
    negative_marks = Column(Float, default=0.0, nullable=False)
    question_order = Column(Integer, default=1, nullable=False)

    __table_args__ = (
        UniqueConstraint("examination_id", "question_id", name="uq_exam_question"),
    )

    # Relationships
    examination = relationship("Examination", back_populates="exam_questions")
    question = relationship("Question", back_populates="examination_links")
