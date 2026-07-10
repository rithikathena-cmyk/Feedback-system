from sqlalchemy.orm import Session
from models.question import Question
from models.teacher import Teacher
from models.feedback import Feedback
from models.question_option import QuestionOption

from services.feedback_service import FeedbackService


class AdminService:

    def get_teachers(self, db: Session):
        teachers = db.query(Teacher).all()
        return [
            {
                "teacher_id": t.teacher_id,
                "name": t.name,
                "department": t.department
            }
            for t in teachers
        ]

    def teacher_report(
        self,
        db: Session,
        teacher_id: str
    ):
        return FeedbackService().teacher_analytics(db, teacher_id)

    def admin_dashboard(
        self,
        db: Session
    ):
        # 5‑point rating scale (matches FeedbackService)
        rating_map = {
            "Excellent": 5,
            "Very Good": 4,
            "Good": 3,
            "Average": 2,
            "Needs Improvement": 1,
        }

        teachers = db.query(Teacher).all()
        total_teachers = len(teachers)

        feedbacks = db.query(Feedback).all()
        total_feedbacks = len(feedbacks)

        students = len(set(f.register_no for f in feedbacks))

        # Overall distribution with 5 categories
        distribution = {
            "Excellent": 0,
            "Very Good": 0,
            "Good": 0,
            "Average": 0,
            "Needs Improvement": 0,
        }

        total_score = 0

        for feedback in feedbacks:
            option = (
                db.query(QuestionOption)
                .filter(QuestionOption.id == feedback.option_id)
                .first()
            )

            if option and option.option_text in distribution:
                distribution[option.option_text] += 1
                total_score += rating_map[option.option_text]

        overall_average = (
            round(total_score / total_feedbacks, 2)
            if total_feedbacks else 0
        )

        # Teacher ranking (based on average rating from each teacher's analytics)
        teacher_ranking = []

        for teacher in teachers:
            report = FeedbackService().teacher_analytics(db, teacher.teacher_id)
            # 'average_rating' is inside 'summary'
            avg_rating = report.get("summary", {}).get("average_rating", 0)
            teacher_ranking.append({
                "teacher_id": teacher.teacher_id,
                "teacher_name": teacher.name,
                "department": teacher.department,
                "rating": avg_rating
            })

        teacher_ranking.sort(
            key=lambda x: x["rating"],
            reverse=True
        )

        # Teacher chart (for visualisation)
        teacher_chart = []
        for teacher in teachers:
            report = FeedbackService().teacher_analytics(db, teacher.teacher_id)
            teacher_chart.append({
                "teacher_name": teacher.name,
                "department": teacher.department,
                "rating": report.get("summary", {}).get("average_rating", 0),
                "feedback_count": report.get("summary", {}).get("responses", 0)
            })

        # Department chart
        department_data = {}
        for teacher in teacher_chart:
            dept = teacher["department"]
            if dept not in department_data:
                department_data[dept] = []
            department_data[dept].append(teacher["rating"])

        department_chart = []
        for dept, ratings in department_data.items():
            department_chart.append({
                "department": dept,
                "average_rating": round(sum(ratings) / len(ratings), 2)
            })

        return {
            "total_teachers": total_teachers,
            "total_students": students,
            "total_feedbacks": total_feedbacks,
            "overall_average_rating": overall_average,
            "overall_distribution": distribution,
            "teacher_ranking": teacher_ranking,
            "teacher_chart": teacher_chart,
            "department_chart": department_chart
        }