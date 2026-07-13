from sqlalchemy import Boolean, ForeignKey, Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from typing import TYPE_CHECKING
from app.database import Base

if TYPE_CHECKING:
    from .teacher import Teacher
class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True)

    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teachers.id"),
        nullable=False,
    )

    question: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # remark: Mapped[str | None] = mapped_column(
    #     String(50),
    #     nullable=True,
    # )

    active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
    )

    question_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    teacher: Mapped["Teacher"] = relationship(
        "Teacher",
        back_populates="questions",
    )

    options: Mapped[list["QuestionOption"]] = relationship(
        "QuestionOption",
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="QuestionOption.option_order",
    )


pass

class QuestionOption(Base):
    __tablename__ = "question_options"

    id: Mapped[int] = mapped_column(primary_key=True)

    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id"),
        nullable=False,
    )

    option_text: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    option_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    question: Mapped["Question"] = relationship(
        "Question",
        back_populates="options",
    )


# from sqlalchemy import String
# from sqlalchemy.orm import Mapped, mapped_column

# from core.database import Base


# class Student(Base):
#     __tablename__ = "students"

#     id: Mapped[int] = mapped_column(primary_key=True)

#     register_no: Mapped[str] = mapped_column(
#         String(20),
#         unique=True,
#         nullable=False,
#     )

#     name: Mapped[str] = mapped_column(
#         String(100),
#         nullable=False,
#     )

#     department: Mapped[str] = mapped_column(
#         String(50),
#         nullable=False,
#     )

#     year: Mapped[int] = mapped_column(nullable=False)

#     section: Mapped[str] = mapped_column(
#         String(10),
#         nullable=False,
#     )

#     active: Mapped[bool] = mapped_column(default=True)


pass

