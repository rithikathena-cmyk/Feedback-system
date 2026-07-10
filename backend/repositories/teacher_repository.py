from sqlalchemy.orm import Session

from models.teacher import Teacher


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