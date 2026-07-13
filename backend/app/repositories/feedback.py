from sqlalchemy.orm import Session
from app.models import Feedback, QuestionOption, Question, Teacher
from app.schemas import FeedbackCreate, QuestionCreate, QuestionUpdate
from typing import List, Optional
class FeedbackRepository:

    def has_submitted(
        self,
        db: Session,
        register_no: str,
        teacher_id: str = None,
    ):
        query = db.query(Feedback).filter(Feedback.register_no == register_no)
        if teacher_id:
            query = query.join(Question).join(Teacher).filter(Teacher.teacher_id == teacher_id)
        return query.first()

    def create_many(
        self,
        db: Session,
        feedback_list: list[Feedback],
    ):
        db.add_all(feedback_list)
        db.commit()

        for feedback in feedback_list:
            db.refresh(feedback)

        return feedback_list


pass


