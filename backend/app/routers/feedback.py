from app.security import get_current_admin, get_current_teacher, get_current_user_token
from app.schemas import *
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.security import get_current_teacher
from app.services import FeedbackService
from app.schemas import FeedbackCreate, BulkQuestionCreate, QuestionCreate, QuestionUpdate, QuestionResponse, StudentLogin
feedback_router = APIRouter(prefix="/feedback", tags=["Feedback"])
@feedback_router.post(
    "/teachers/login",
    tags=["Teacher"],
    summary="Teacher Login",
)
def teacher_login(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return feedback_service.teacher_login(
        db=db,
        teacher_id=teacher_id,
    )


@feedback_router.get(
    "/questions",
    tags=["Teacher"],
    summary="Get All Questions",
    response_model=list[QuestionResponse],
)
def get_questions(
    db: Session = Depends(get_db),
):
    return feedback_service.get_questions(db)


@feedback_router.post(
    "/questions",
    tags=["Teacher"],
    summary="Create 15 Questions",
)
def create_questions(
    request: BulkQuestionCreate,
    db: Session = Depends(get_db),
):
    return feedback_service.create_questions(
        db=db,
        data=request,
    )


@feedback_router.put(
    "/questions/{question_id}",
    tags=["Teacher"],
    summary="Update Question",
)
def update_question(
    question_id: int,
    request: QuestionUpdate,
    db: Session = Depends(get_db),
):
    return feedback_service.update_question(
        db=db,
        teacher_id=request.teacher_id,
        question_id=question_id,
        new_question=request.question,
        options=request.options,
    )


@feedback_router.delete(
    "/questions/{question_id}",
    tags=["Teacher"],
    summary="Delete Question",
)
def delete_question(
    question_id: int,
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return feedback_service.delete_question(
        db=db,
        teacher_id=teacher_id,
        question_id=question_id,
    )


@feedback_router.get(
    "/teachers/{teacher_id}/questions",
    tags=["Teacher"],
    summary="Get Questions By Teacher",
    response_model=list[QuestionResponse],
)
def get_questions_by_teacher(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return feedback_service.get_questions_by_teacher(
        db=db,
        teacher_id=teacher_id,
    )


@feedback_router.get(
    "/teachers/{teacher_id}/analytics",
    tags=["Teacher"],
    summary="Teacher Analytics Dashboard",
)
def teacher_analytics(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return feedback_service.teacher_analytics(
        db=db,
        teacher_id=teacher_id,
    )


# Student APIs

@feedback_router.post(
    "/student/login",
    tags=["Student"],
    summary="Student Login",
)
def student_login(
    register_no: str,
    db: Session = Depends(get_db),
):
    return feedback_service.student_login(
        db=db,
        register_no=register_no,
    )


@feedback_router.get(
    "/student/subjects",
    tags=["Student"],
    summary="Get Subjects and Teachers",
)
def get_student_subjects(
    register_no: str,
    db: Session = Depends(get_db),
):
    teachers = db.query(Teacher).all()
    results = []
    for t in teachers:
        submitted = feedback_service.feedback_repo.has_submitted(db, register_no, t.teacher_id) is not None
        results.append({
            "teacher_id": t.teacher_id, 
            "name": t.name, 
            "department": t.department, 
            "subject": t.subject,
            "has_submitted": submitted
        })
    return results

@feedback_router.get(
    "/student/questions/{teacher_id}",
    tags=["Student"],
    summary="Get Questions for Feedback by Teacher",
    response_model=list[QuestionResponse],
)
def get_student_questions(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return feedback_service.get_questions_by_teacher(db=db, teacher_id=teacher_id)


@feedback_router.post(
    "/submit",
    tags=["Student"],
    summary="Submit Feedback",
)
def submit_feedback(
    request: FeedbackCreate,
    db: Session = Depends(get_db),
):
    return feedback_service.submit_feedback(
        db=db,
        request=request,
    )


pass
pass

