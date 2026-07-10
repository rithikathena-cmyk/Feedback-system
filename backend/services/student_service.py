# from fastapi import HTTPException
# from sqlalchemy.orm import Session

# from models.student import Student
# from repositories.student_repository import StudentRepository


# class StudentService:

#     def __init__(self):
#         self.repository = StudentRepository()

#     def create_student(
#         self,
#         db: Session,
#         register_no: str,
#         name: str,
#         department: str,
#         year: int,
#         section: str,
#     ):
#         existing = self.repository.get_by_register_no(
#             db,
#             register_no,
#         )

#         if existing:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Register number already exists",
#             )

#         student = Student(
#             register_no=register_no,
#             name=name,
#             department=department,
#             year=year,
#             section=section,
#         )

#         return self.repository.create(db, student)

#     def get_students(self, db: Session):
#         return self.repository.get_all(db)