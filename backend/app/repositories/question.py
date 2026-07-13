from sqlalchemy.orm import Session
from app.models import Feedback, QuestionOption, Question, Teacher
from app.schemas import FeedbackCreate, QuestionCreate, QuestionUpdate
from typing import List, Optional
class QuestionRepository:

    # -------------------------
    # Create
    # -------------------------
    def create(
        self,
        db: Session,
        question: Question,
    ):
        db.add(question)
        db.flush()
        return question

    # -------------------------
    # Get All Active Questions
    # -------------------------
    def get_all(
        self,
        db: Session,
    ):
        return (
            db.query(Question)
            .options(joinedload(Question.options))
            .filter(Question.active)
            .order_by(Question.question_order)
            .all()
        )

    # -------------------------
    # Get Question By ID
    # -------------------------
    def get_by_id(
        self,
        db: Session,
        question_id: int,
    ):
        return (
            db.query(Question)
            .options(joinedload(Question.options))
            .filter(
                Question.id == question_id,
                Question.active,
            )
            .first()
        )

    # -------------------------
    # Count Teacher Questions
    # -------------------------
    def count_by_teacher(
        self,
        db: Session,
        teacher_id: int,
    ):
        return (
            db.query(Question)
            .filter(
                Question.teacher_id == teacher_id,
                Question.active,
            )
            .count()
        )

    # -------------------------
    # Update Question
    # -------------------------
    def update(
        self,
        db: Session,
        question: Question,
        text: str,
    ):
        question.question = text
        db.flush()
        return question

    # -------------------------
    # Soft Delete
    # -------------------------
    def soft_delete(
        self,
        db: Session,
        question: Question,
    ):
        question.active = False
        db.commit()
        db.refresh(question)
        return question

    # -------------------------
    # Check Duplicate Question
    # -------------------------
    def get_by_text(
        self,
        db: Session,
        teacher_id: int,
        question: str,
    ):
        return (
            db.query(Question)
            .filter(
                Question.teacher_id == teacher_id,
                func.lower(func.trim(Question.question))
                == question.strip().lower(),
                Question.active,
            )
            .first()
        )

    # -------------------------
    # Get Questions By Teacher
    # -------------------------
    def get_by_teacher(
        self,
        db: Session,
        teacher_id: int,
    ):
        return (
            db.query(Question)
            .options(joinedload(Question.options))
            .filter(
                Question.teacher_id == teacher_id,
                Question.active,
            )
            .order_by(Question.question_order)
            .all()
        )

    # -------------------------
    # Delete All Questions
    # -------------------------
    def delete_by_teacher(
        self,
        db: Session,
        teacher_id: int,
    ):
        (
            db.query(Question)
            .filter(Question.teacher_id == teacher_id)
            .delete(synchronize_session=False)
        )

        db.commit()

    # -------------------------
    # Check if Teacher Already Has Questions
    # -------------------------
    def has_questions(
        self,
        db: Session,
        teacher_id: int,
    ):
        return (
            db.query(Question)
            .filter(
                Question.teacher_id == teacher_id,
                Question.active,
            )
            .first()
            is not None
        )


pass


