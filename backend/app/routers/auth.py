from app.security import get_current_admin, get_current_teacher, get_current_user_token
from app.schemas import *
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.services import AdminService
from app.schemas import UserRegister, UserLogin, TeacherLogin, RefreshTokenRequest
auth_router = APIRouter(prefix="/auth", tags=["Authentication"])
@auth_router.post("/register")
def register(
    user: UserRegister,
    db: Session = Depends(get_db)
):

    existing_username = (
        db.query(User)
        .filter(User.username == user.username)
        .first()
    )

    if existing_username:
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        )

    existing_email = (
        db.query(User)
        .filter(User.email == user.email)
        .first()
    )

    if existing_email:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password_hash=hash_password(user.password),
        role="User"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully"
    }


@auth_router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    pass
    pass

    db_user = db.query(User).filter(
        User.username == form_data.username).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password")

    if not verify_password(form_data.password, db_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password")

    access_token = create_access_token(
        data={"sub": db_user.username, "role": db_user.role})
    refresh_token = create_refresh_token(
        data={"sub": db_user.username, "role": db_user.role})

    db_token = RefreshToken(user_id=db_user.username, token=refresh_token)
    db.add(db_token)
    db.commit()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "refresh_token": refresh_token,
        "username": db_user.username
    }


@auth_router.post("/teacher/login")
def teacher_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    pass
    pass
    pass

    teacher = db.query(Teacher).filter(
        Teacher.teacher_id == form_data.username).first()
    if not teacher or not verify_password(
            form_data.password, teacher.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Teacher ID or password")

    access_token = create_access_token(
        data={"sub": teacher.teacher_id, "role": "teacher"})
    refresh_token = create_refresh_token(
        data={"sub": teacher.teacher_id, "role": "teacher"})

    db_token = RefreshToken(user_id=teacher.teacher_id, token=refresh_token)
    db.add(db_token)
    db.commit()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "refresh_token": refresh_token,
        "teacher_id": teacher.teacher_id
    }


pass

pass
pass

pass

