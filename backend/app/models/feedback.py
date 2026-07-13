from sqlalchemy import Boolean, ForeignKey, Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from typing import TYPE_CHECKING
from app.database import Base
class Feedback(Base):
    __tablename__ = "feedback"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    register_no: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id"),
        nullable=False,
    )

    option_id: Mapped[int] = mapped_column(
        ForeignKey("question_options.id"),
        nullable=False,
    )

    remark: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )


pass

