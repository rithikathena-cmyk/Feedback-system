from __future__ import annotations

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from core.database import Base

if TYPE_CHECKING:
    from .teacher import Teacher
    from .question_option import QuestionOption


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
