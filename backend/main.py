from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.database import Base, engine
from core.openapi import custom_openapi
from models import *

from routers.feedback import router as feedback_router
from routers import admin
from routers import teacher
from routers.auth import router as auth_router
from routers.files import router as files_router

app = FastAPI(
    title="Feedback System API",
    version="1.0.0",
    openapi_tags=[
        {"name": "Teacher", "description": "Teacher Login and Question Management APIs"},
        {"name": "Student", "description": "Student Login and Feedback Submission APIs"},
        {"name": "Admin", "description": "Admin APIs"},
        {"name": "System", "description": "System APIs"},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(feedback_router)
app.include_router(admin.router)
app.include_router(teacher.router)
app.include_router(auth_router)
app.include_router(files_router)

@app.get("/", tags=["System"], summary="Home")
def home():
    return {"message": "Feedback System Running"}

Base.metadata.create_all(bind=engine)

app.openapi = lambda: custom_openapi(app)