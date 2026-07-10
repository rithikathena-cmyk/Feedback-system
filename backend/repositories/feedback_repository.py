from sqlalchemy.orm import Session

from models.feedback import Feedback


class FeedbackRepository:

    def has_submitted(
        self,
        db: Session,
        register_no: str,
    ):
        return (
            db.query(Feedback)
            .filter(Feedback.register_no == register_no)
            .first()
        )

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