from fastapi import HTTPException
from sqlalchemy.orm import Session

from models.feedback import Feedback
from models.question import Question
from models.question_option import QuestionOption
from models.teacher import Teacher

from repositories.feedback_repository import FeedbackRepository
from repositories.question_option_repository import QuestionOptionRepository
from repositories.question_repository import QuestionRepository
from repositories.teacher_repository import TeacherRepository

from schemas.question import BulkQuestionCreate, OptionCreate


class FeedbackService:

    def __init__(self):
        self.teacher_repo = TeacherRepository()
        self.question_repo = QuestionRepository()
        self.option_repo = QuestionOptionRepository()
        self.feedback_repo = FeedbackRepository()

    # =====================================================
    # Teacher Login
    # =====================================================
    def teacher_login(self, db: Session, teacher_id: str):
        teacher = self.get_teacher(db=db, teacher_id=teacher_id)

        return {
            "message": "Login successful",
            "teacher_id": teacher.teacher_id,
            "teacher_name": teacher.name,
            "department": teacher.department,
        }

    # =====================================================
    # Get Teacher (Validation)
    # =====================================================
    def get_teacher(self, db: Session, teacher_id: str):
        teacher = self.teacher_repo.get_by_teacher_id(db, teacher_id)

        if not teacher:
            raise HTTPException(
                status_code=404,
                detail="Invalid Teacher ID",
            )
        return teacher

    # =====================================================
    # Create 15 Questions
    # =====================================================
    def create_questions(self, db: Session, data: BulkQuestionCreate):
        teacher = self.get_teacher(db=db, teacher_id=data.teacher_id)

        if self.question_repo.count_by_teacher(db, teacher.id) > 0:
            raise HTTPException(
                status_code=400,
                detail="Questions already exist for this teacher.",
            )

        if len(data.questions) != 15:
            raise HTTPException(
                status_code=400,
                detail="Exactly 15 questions are required.",
            )

        created_questions = []

        try:
            for index, item in enumerate(data.questions, start=1):
                if self.question_repo.get_by_text(db, teacher.id, item.question):
                    raise HTTPException(
                        status_code=400,
                        detail=f"Duplicate question: {item.question}",
                    )

                question = Question(
                    teacher_id=teacher.id,
                    question=item.question,
                    question_order=index,
                )

                question = self.question_repo.create(db, question)

                self.option_repo.create_many(
                    db=db,
                    question_id=question.id,
                    options=item.options,
                )

                created_questions.append(question)

            db.commit()

            return {
                "message": "15 questions created successfully.",
                "teacher_id": data.teacher_id,
                "total_questions": len(created_questions),
            }

        except Exception:
            db.rollback()
            raise

    # =====================================================
    # Get All Questions
    # =====================================================
    def get_questions(self, db: Session):
        return self.question_repo.get_all(db)

    # =====================================================
    # Get Questions By Teacher
    # =====================================================
    def get_questions_by_teacher(self, db: Session, teacher_id: str):
        teacher = self.get_teacher(db=db, teacher_id=teacher_id)
        return self.question_repo.get_by_teacher(db, teacher.id)

    # =====================================================
    # Update Question (UPDATED – in-place option update)
    # =====================================================
    def update_question(
        self,
        db: Session,
        teacher_id: str,
        question_id: int,
        new_question: str,
        options: list[OptionCreate],
    ):
        teacher = self.get_teacher(db=db, teacher_id=teacher_id)

        question = self.question_repo.get_by_id(db, question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        if question.teacher_id != teacher.id:
            raise HTTPException(
                status_code=403,
                detail="You are not allowed to update this question.",
            )

        duplicate = self.question_repo.get_by_text(db, teacher.id, new_question)
        if duplicate and duplicate.id != question.id:
            raise HTTPException(status_code=400, detail="Question already exists.")

        try:
            # 1. Update the question text
            self.question_repo.update(db, question, new_question)

            # 2. Fetch existing options
            existing_options = self.option_repo.get_by_question(db, question.id)

            # 3. Validate option count – cannot change the number of options
            if len(existing_options) != len(options):
                raise HTTPException(
                    status_code=400,
                    detail="Cannot change the number of options."
                )

            # 4. Update each option's text in place (keeping same IDs)
            for existing, new in zip(existing_options, options):
                existing.option_text = new.option_text

            # 5. Commit and refresh
            db.commit()
            db.refresh(question)

            return {
                "message": "Question updated successfully.",
                "question_id": question.id,
            }

        except Exception:
            db.rollback()
            raise

    # =====================================================
    # Delete Question
    # =====================================================
    def delete_question(self, db: Session, teacher_id: str, question_id: int):
        teacher = self.get_teacher(db=db, teacher_id=teacher_id)

        question = self.question_repo.get_by_id(db, question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        if question.teacher_id != teacher.id:
            raise HTTPException(
                status_code=403,
                detail="You are not allowed to delete this question.",
            )

        self.question_repo.soft_delete(db, question)
        db.commit()

        return {"message": "Question deleted successfully."}

    # =====================================================
    # Teacher Analytics
    # =====================================================
    def teacher_analytics(self, db: Session, teacher_id: str):
        # 5‑point rating scale
        rating_map = {
            "Excellent": 5,
            "Very Good": 4,
            "Good": 3,
            "Average": 2,
            "Needs Improvement": 1,
        }

        teacher = db.query(Teacher).filter(Teacher.teacher_id == teacher_id).first()

        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher not found.")

        questions = db.query(Question).filter(Question.teacher_id == teacher.id).all()

        question_data = []
        for index, q in enumerate(questions, start=1):
            question_data.append({"question_no": index, "question": q.question})

        question_ids = [q.id for q in questions]

        feedback_rows = (
            db.query(Feedback, QuestionOption.option_text)
            .join(QuestionOption, Feedback.option_id == QuestionOption.id)
            .filter(Feedback.question_id.in_(question_ids))
            .all()
        )

        # Overall distribution with 5 categories
        distribution = {
            "Excellent": 0,
            "Very Good": 0,
            "Good": 0,
            "Average": 0,
            "Needs Improvement": 0,
        }
        total_score = 0
        remarks = []

        for feedback, option_text in feedback_rows:
            if option_text in distribution:
                distribution[option_text] += 1
                total_score += rating_map[option_text]

            if feedback.remark:
                remarks.append(feedback.remark)

        total_feedback = len(feedback_rows)

        average_rating = round(total_score / total_feedback, 2) if total_feedback else 0

        # ================= QUESTION PERFORMANCE =================
        question_scores = []
        question_analysis = []

        for q in questions:
            counts = {
                "Excellent": 0,
                "Very Good": 0,
                "Good": 0,
                "Average": 0,
                "Needs Improvement": 0,
            }

            score = 0
            total = 0

            question_feedbacks = (
                db.query(QuestionOption.option_text)
                .join(Feedback, Feedback.option_id == QuestionOption.id)
                .filter(Feedback.question_id == q.id)
                .all()
            )

            for row in question_feedbacks:
                option = row.option_text

                if option in counts:
                    counts[option] += 1
                    score += rating_map[option]
                    total += 1

            avg_score = round(score / total, 2) if total else 0

            question_scores.append({
                "question": q.question,
                "score": avg_score,
            })

            # This dictionary now includes all 5 rating categories
            question_analysis.append({
                "question": q.question,
                "Excellent": counts["Excellent"],
                "Very Good": counts["Very Good"],
                "Good": counts["Good"],
                "Average": counts["Average"],
                "Needs Improvement": counts["Needs Improvement"],
                "score": avg_score,
            })

        best_question = {}
        lowest_question = {}

        if question_scores:
            best_question = max(question_scores, key=lambda x: x["score"])
            lowest_question = min(question_scores, key=lambda x: x["score"])

        return {
            "teacher": {
                "teacher_id": teacher.teacher_id,
                "name": teacher.name,
                "department": teacher.department,
            },
            "summary": {
                "total_questions": len(questions),
                "students": len(set(f.register_no for f, _ in feedback_rows)),
                "responses": total_feedback,
                "average_rating": average_rating,
            },
            "questions": question_data,
            "distribution": distribution,
            "question_analysis": question_analysis,
            "performance": {
                "best_question": best_question,
                "lowest_question": lowest_question
            },
            "remarks": remarks,
        }

    # =====================================================
    # Student Login
    # =====================================================
    def student_login(self, db: Session, register_no: str):
        # Convert short number to full register number
        if register_no.isdigit():
            register_no = f"22IT{int(register_no):03d}"

        if self.feedback_repo.has_submitted(db, register_no):
            raise HTTPException(
                status_code=400,
                detail="Feedback already submitted.",
            )

        return {
            "allowed": True,
            "message": "Proceed to feedback.",
            "register_no": register_no,
        }

    # =====================================================
    # Submit Feedback
    # =====================================================
    def submit_feedback(self, db: Session, request):
        if self.feedback_repo.has_submitted(db, request.register_no):
            raise HTTPException(
                status_code=400,
                detail="Feedback already submitted.",
            )

        questions = self.question_repo.get_all(db)
        expected_ids = {q.id for q in questions}
        received_ids = {resp.question_id for resp in request.responses}

        if expected_ids != received_ids:
            missing = sorted(expected_ids - received_ids)
            extra = sorted(received_ids - expected_ids)
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Invalid feedback submission.",
                    "missing_question_ids": missing,
                    "unexpected_question_ids": extra,
                },
            )

        # Duplicate question check
        if len({r.question_id for r in request.responses}) != len(request.responses):
            raise HTTPException(status_code=400, detail="Duplicate questions found.")

        feedbacks = []
        for response in request.responses:
            question = self.question_repo.get_by_id(db, response.question_id)
            if not question:
                raise HTTPException(
                    status_code=404,
                    detail=f"Question {response.question_id} not found.",
                )

            option = self.option_repo.get_by_question_and_order(
                db, response.question_id, response.option_order
            )
            if not option:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid option for Question {response.question_id}",
                )

            feedbacks.append(
                Feedback(
                    register_no=request.register_no,
                    question_id=response.question_id,
                    option_id=option.id,
                    remark=response.remark,
                )
            )

        try:
            self.feedback_repo.create_many(db, feedbacks)
            db.commit()
            return {
                "message": "Feedback submitted successfully.",
                "total_answers": len(feedbacks),
            }
        except Exception:
            db.rollback()
            raise