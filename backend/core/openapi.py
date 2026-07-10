from fastapi.openapi.utils import get_openapi
from sqlalchemy.orm import Session

from core.database import SessionLocal
from models.question import Question


def custom_openapi(app):
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        routes=app.routes,
    )

    # =====================================================
    # Order Swagger Paths
    # =====================================================
    ordered_paths = [
        "/feedback/teachers/login",
        "/feedback/questions",
        "/feedback/questions/{question_id}",
        "/feedback/student/login",
        "/feedback/student/questions",
        "/feedback/submit",
        "/feedback/teachers/{teacher_id}/questions",
        "/",
    ]

    new_paths = {}

    for path in ordered_paths:
        if path in openapi_schema["paths"]:
            new_paths[path] = openapi_schema["paths"][path]

    for path, value in openapi_schema["paths"].items():
        if path not in new_paths:
            new_paths[path] = value

    openapi_schema["paths"] = new_paths

    db: Session = SessionLocal()

    try:
        # =====================================================
        # Dynamic Example for Feedback Submission
        # =====================================================
        questions = (
            db.query(Question)
            .filter(Question.active == True)
            .order_by(Question.question_order)
            .all()
        )

        responses = []

        for question in questions:
            responses.append(
                {
                    "question_id": question.id,
                    "option_order": 1,
                    "remark": "",
                }
            )

        submit_example = {
            "register_no": "",
            "responses": responses,
        }

        print(openapi_schema["paths"].keys())

        submit_api = openapi_schema["paths"].get("/feedback/submit")

        if submit_api:
            submit_api = submit_api["post"]

            submit_api["requestBody"]["content"]["application/json"]["examples"] = {
                "Submit Feedback": {
                    "summary": "Submit Feedback",
                    "value": submit_example,
                }
            }

        # =====================================================
        # Example for Create 15 Questions
        # =====================================================
        create_questions = openapi_schema["paths"]["/feedback/questions"]["post"]

        question_list = []

        for i in range(1, 16):
            question_list.append(
                {
                    "question": f"Question {i}",
                    "options": [
                        {
                            "option_text": "Excellent"
                        },
                        {
                            "option_text": "Good"
                        },
                        {
                            "option_text": "Average"
                        },
                        {
                            "option_text": "Poor"
                        },
                        {
                            "option_text": "Very Poor"
                        },
                    ],
                }
            )

        create_questions["requestBody"]["content"]["application/json"]["examples"] = {
            "15 Questions": {
                "summary": "Create all 15 Questions",
                "value": {
                    "teacher_id": "T001",
                    "questions": question_list,
                },
            }
        }

    finally:
        db.close()

    app.openapi_schema = openapi_schema
    return app.openapi_schema