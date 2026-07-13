from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from app.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user_token(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[
                settings.ALGORITHM])
        return payload
    except JWTError:
        raise credentials_exception

def get_current_teacher(payload: dict = Depends(get_current_user_token)):
    if payload.get("role") != "teacher":
        raise HTTPException(
            status_code=403,
            detail="Not authorized as teacher")
    return payload

def get_current_admin(payload: dict = Depends(get_current_user_token)):
    if payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Not authorized as admin")
    return payload
