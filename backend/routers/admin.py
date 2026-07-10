from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from models.admin import Admin
from models.feedback import Feedback
from services.admin_service import AdminService

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

service = AdminService()


# ==================== AUTH ====================
@router.post("/login")
def admin_login(
    username: str,
    password: str,
    db: Session = Depends(get_db)
):
    from core.security import verify_password
    
    admin = (
        db.query(Admin)
        .filter(Admin.username == username)
        .first()
    )

    if not admin or not verify_password(password, admin.password):
        raise HTTPException(
            status_code=401,
            detail="Invalid Admin Login"
        )

    return {
        "message": "Login Successful",
        "admin_id": admin.id
    }


# ==================== DASHBOARD ====================
@router.get("/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db)
):
    return service.admin_dashboard(db)


# ==================== TEACHERS ====================
@router.get("/teachers")
def get_all_teachers(
    db: Session = Depends(get_db)
):
    return service.get_teachers(db)


@router.get("/teachers/{teacher_id}/report")
def teacher_report(
    teacher_id: str,
    db: Session = Depends(get_db)
):
    return service.teacher_report(db, teacher_id)


# ==================== FEEDBACK (NEW) ====================
@router.get("/feedback")
def get_all_feedback(
    db: Session = Depends(get_db)
):
    from models.question import Question
    from models.question_option import QuestionOption
    from models.teacher import Teacher
    
    feedbacks = db.query(Feedback).all()

    result = []
    for feedback in feedbacks:
        question = db.query(Question).filter(Question.id == feedback.question_id).first()
        option = db.query(QuestionOption).filter(QuestionOption.id == feedback.option_id).first()
        teacher = db.query(Teacher).filter(Teacher.id == question.teacher_id).first() if question else None
        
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