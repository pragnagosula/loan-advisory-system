# backend/app/routers/auth.py
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta
from app.models.user import UserCreate, UserLogin, Token, UserResponse
from app.services.auth_service import create_user, authenticate_user, get_current_user
from app.utils.security import create_access_token
from app.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])  # ← This line!

@router.post("/register", response_model=dict)
def register(user: UserCreate):
    user_id = create_user(user.email, user.password, user.full_name, user.phone)
    return {"message": "User created successfully", "user_id": user_id}

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["email"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=dict)
def read_users_me(current_user: dict = Depends(get_current_user)):
    return {
        "id": str(current_user["_id"]),
        "email": current_user["email"],
        "full_name": current_user["full_name"],
        "phone": current_user["phone"]
    }