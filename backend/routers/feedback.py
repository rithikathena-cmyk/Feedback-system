from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.database import get_db

from schemas.feedback import FeedbackCreate
from schemas.question import (
    BulkQuestionCreate,
    QuestionResponse,
    QuestionUpdate,
)

from services.feedback_service import FeedbackService

router = APIRouter(
    prefix="/feedback",
)

service = FeedbackService()


# =====================================================
# Teacher APIs
# =====================================================

@router.post(
    "/teachers/login",
    tags=["Teacher"],
    summary="Teacher Login",
)
def teacher_login(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return service.teacher_login(
        db=db,
        teacher_id=teacher_id,
    )


@router.get(
    "/questions",
    tags=["Teacher"],
    summary="Get All Questions",
    response_model=list[QuestionResponse],
)
def get_questions(
    db: Session = Depends(get_db),
):
    return service.get_questions(db)


@router.post(
    "/questions",
    tags=["Teacher"],
    summary="Create 15 Questions",
)
def create_questions(
    request: BulkQuestionCreate,
    db: Session = Depends(get_db),
):
    return service.create_questions(
        db=db,
        data=request,
    )


@router.put(
    "/questions/{question_id}",
    tags=["Teacher"],
    summary="Update Question",
)
def update_question(
    question_id: int,
    request: QuestionUpdate,
    db: Session = Depends(get_db),
):
    return service.update_question(
        db=db,
        teacher_id=request.teacher_id,
        question_id=question_id,
        new_question=request.question,
        options=request.options,
    )


@router.delete(
    "/questions/{question_id}",
    tags=["Teacher"],
    summary="Delete Question",
)
def delete_question(
    question_id: int,
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return service.delete_question(
        db=db,
        teacher_id=teacher_id,
        question_id=question_id,
    )


@router.get(
    "/teachers/{teacher_id}/questions",
    tags=["Teacher"],
    summary="Get Questions By Teacher",
    response_model=list[QuestionResponse],
)
def get_questions_by_teacher(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return service.get_questions_by_teacher(
        db=db,
        teacher_id=teacher_id,
    )


@router.get(
    "/teachers/{teacher_id}/analytics",
    tags=["Teacher"],
    summary="Teacher Analytics Dashboard",
)
def teacher_analytics(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return service.teacher_analytics(
        db=db,
        teacher_id=teacher_id,
    )


# =====================================================
# Student APIs
# =====================================================

@router.post(
    "/student/login",
    tags=["Student"],
    summary="Student Login",
)
def student_login(
    register_no: str,
    db: Session = Depends(get_db),
):
    return service.student_login(
        db=db,
        register_no=register_no,
    )


@router.get(
    "/student/questions",
    tags=["Student"],
    summary="Get Questions for Feedback",
    response_model=list[QuestionResponse],
)
def get_student_questions(
    db: Session = Depends(get_db),
):
    return service.get_questions(db)


@router.post(
    "/submit",
    tags=["Student"],
    summary="Submit Feedback",
)
def submit_feedback(
    request: FeedbackCreate,
    db: Session = Depends(get_db),
):
    return service.submit_feedback(
        db=db,
        request=request,
    )