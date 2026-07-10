from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from core.database import Base


class Admin(Base):

    __tablename__ = "admins"


    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )


    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )


    password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )