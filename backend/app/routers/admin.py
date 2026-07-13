from app.security import get_current_admin, get_current_teacher, get_current_user_token
from app.schemas import *
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.security import get_current_admin
from app.services import AdminService, FeedbackService
from app.schemas import AdminCreate
admin_router = APIRouter(prefix="/admin", tags=["Admin"])
@admin_router.post("/register")
def admin_register(
    admin_in: AdminCreate,
    db: Session = Depends(get_db)
):
    existing_admin = db.query(Admin).filter(
        Admin.username == admin_in.username).first()
    if existing_admin:
        raise HTTPException(
            status_code=400,
            detail="Username already registered"
        )
    new_admin = Admin(
        username=admin_in.username,
        password=hash_password(admin_in.password)
    )
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return {
        "message": "Admin registered successfully",
        "username": new_admin.username}


@admin_router.post("/login")
def admin_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    pass
    pass

    admin = (
        db.query(Admin)
        .filter(Admin.username == form_data.username)
        .first()
    )

    if not admin or not verify_password(form_data.password, admin.password):
        raise HTTPException(
            status_code=401,
            detail="Invalid Admin Login"
        )

    access_token = create_access_token(
        data={"sub": admin.username, "role": "admin"})
    refresh_token = create_refresh_token(
        data={"sub": admin.username, "role": "admin"})

    db_token = RefreshToken(user_id=admin.username, token=refresh_token)
    db.add(db_token)
    db.commit()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "refresh_token": refresh_token,
        "admin_id": admin.id
    }


@admin_router.get("/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return admin_service.admin_dashboard(db)


@admin_router.get("/teachers")
def get_all_teachers(
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return admin_service.get_teachers(db)


@admin_router.post("/teachers")
def create_teacher(
    teacher_data: TeacherCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    pass
    pass

    existing = db.query(Teacher).filter(
        (Teacher.teacher_id == teacher_data.teacher_id) |
        (Teacher.email == teacher_data.email)
    ).first()

    if existing:
        raise HTTPException(status_code=400,
                            detail="Teacher ID or Email already exists")

    new_teacher = Teacher(
        teacher_id=teacher_data.teacher_id,
        name=teacher_data.name,
        department=teacher_data.department,
        email=teacher_data.email,
        password_hash=hash_password(teacher_data.password)
    )
    db.add(new_teacher)
    db.commit()
    db.refresh(new_teacher)

    return {"message": "Teacher created successfully",
            "teacher_id": new_teacher.teacher_id}


@admin_router.put("/teachers/{teacher_id}")
def update_teacher(
    teacher_id: str,
    teacher_update: TeacherUpdate,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    teacher = db.query(Teacher).filter(Teacher.teacher_id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")

    if teacher_update.name is not None:
        teacher.name = teacher_update.name
    if teacher_update.department is not None:
        teacher.department = teacher_update.department
    if teacher_update.email is not None:
        teacher.email = teacher_update.email
    if teacher_update.password is not None and teacher_update.password != "":
        teacher.password_hash = hash_password(teacher_update.password)

    db.commit()
    db.refresh(teacher)
    return {"message": "Teacher updated successfully"}



@admin_router.delete("/teachers/{teacher_id}")
def delete_teacher(
    teacher_id: str,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return admin_service.delete_teacher(db, teacher_id)

@admin_router.get("/teachers/{teacher_id}/report")
def teacher_report(
    teacher_id: str,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return admin_service.teacher_report(db, teacher_id)


@admin_router.get("/feedback")
def get_all_feedback(
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    pass
    pass
    pass

    feedbacks = db.query(Feedback).all()

    result = []
    for feedback in feedbacks:
        question = db.query(Question).filter(
            Question.id == feedback.question_id).first()
        option = db.query(QuestionOption).filter(
            QuestionOption.id == feedback.option_id).first()
        teacher = db.query(Teacher).filter(
            Teacher.id == question.teacher_id).first() if question else None

        result.append(
            {
                "Feedback ID": feedback.id,
                "Student Reg No": feedback.register_no,
                "Teacher": teacher.name if teacher else "Unknown",
                "Question": question.question if question else "Unknown",
                "Rating": option.option_text if option else "Unknown",
                "Remark": feedback.remark or ""
            }
        )

    return result


pass
pass

pass
pass

#  schemas\users.py  D:\PDF_Retrival\schemas\users.py
auth_router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

