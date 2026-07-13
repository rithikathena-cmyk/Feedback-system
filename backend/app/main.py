from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.admin import admin_router
from app.routers.auth import auth_router
from app.routers.feedback import feedback_router
from app.routers.files import files_router
from app.openapi import custom_openapi

app = FastAPI(title='Feedback System API')

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(admin_router)
app.include_router(auth_router)
app.include_router(feedback_router)
app.include_router(files_router)

app.openapi = lambda: custom_openapi(app)
