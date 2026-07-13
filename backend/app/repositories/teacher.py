from sqlalchemy.orm import Session
from app.models import Feedback, QuestionOption, Question, Teacher
from app.schemas import FeedbackCreate, QuestionCreate, QuestionUpdate
from typing import List, Optional
class TeacherRepository:

    # def create(
    #     self,
    #     db: Session,
    #     teacher: Teacher,
    # ):
    #     db.add(teacher)
    #     db.commit()
    #     db.refresh(teacher)

    #     return teacher

    # def get_all(
    #     self,
    #     db: Session,
    # ):
    #     return db.query(Teacher).all()

    def get_by_teacher_id(
        self,
        db: Session,
        teacher_id: str,
    ):
        return (
            db.query(Teacher)
            .filter(
                Teacher.teacher_id == teacher_id
            )
            .first()
        )

    def get_all(
        self,
        db: Session,
    ):

        return db.query(Teacher).all()


pass
pass
pass
pass

pass
