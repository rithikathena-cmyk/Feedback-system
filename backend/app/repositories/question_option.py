from sqlalchemy.orm import Session
from app.models import Feedback, QuestionOption, Question, Teacher
from app.schemas import FeedbackCreate, QuestionCreate, QuestionUpdate
from typing import List, Optional
class QuestionOptionRepository:

    def create(
        self,
        db: Session,
        question_id: int,
        option_text: str,
        option_order: int,
    ):
        option = QuestionOption(
            question_id=question_id,
            option_text=option_text,
            option_order=option_order,
        )

        db.add(option)
        db.flush()
        db.refresh(option)

        return option

    def create_many(
        self,
        db: Session,
        question_id: int,
        options,
    ):
        objs = [
            QuestionOption(
                question_id=question_id,
                option_text=option.option_text,
                option_order=index,
            )
            for index, option in enumerate(options, start=1)
        ]

        db.add_all(objs)
        db.flush()

        for obj in objs:
            db.refresh(obj)

        return objs

    def delete_by_question(
        self,
        db: Session,
        question_id: int,
    ):
        (
            db.query(QuestionOption)
            .filter(QuestionOption.question_id == question_id)
            .delete()
        )

    def get_by_question(
        self,
        db: Session,
        question_id: int,
    ):
        return (
            db.query(QuestionOption)
            .filter(QuestionOption.question_id == question_id)
            .order_by(QuestionOption.option_order)
            .all()
        )

    def get_by_id(
        self,
        db: Session,
        option_id: int,
    ):
        return (
            db.query(QuestionOption)
            .filter(QuestionOption.id == option_id)
            .first()
        )

    def get_by_question_and_order(
        self,
        db: Session,
        question_id: int,
        option_order: int,
    ):
        return (
            db.query(QuestionOption)
            .filter(
                QuestionOption.question_id == question_id,
                QuestionOption.option_order == option_order,
            )
            .first()
        )


pass


