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