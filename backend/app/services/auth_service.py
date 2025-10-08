# backend/app/services/auth_service.py - FIXED WITH BETTER TOKEN HANDLING

from datetime import timedelta
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from app.database import users_collection
from app.utils.security import verify_password, get_password_hash, create_access_token, decode_access_token
from app.config import settings
from bson import ObjectId
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def create_user(email: str, password: str, full_name: str, phone: str):
    """Create a new user"""
    # Check if user exists
    if users_collection.find_one({"email": email}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    hashed_password = get_password_hash(password)
    user_data = {
        "email": email,
        "hashed_password": hashed_password,
        "full_name": full_name,
        "phone": phone,
        "created_at": datetime.utcnow()
    }
    
    result = users_collection.insert_one(user_data)
    logger.info(f"User created: {email}")
    return str(result.inserted_id)

def authenticate_user(email: str, password: str):
    """Authenticate user and return user data"""
    try:
        user = users_collection.find_one({"email": email})
        if not user:
            logger.warning(f"Login attempt for non-existent user: {email}")
            return False
        if not verify_password(password, user["hashed_password"]):
            logger.warning(f"Invalid password for user: {email}")
            return False
        logger.info(f"User authenticated successfully: {email}")
        return user
    except Exception as e:
        logger.error(f"Authentication error: {str(e)}")
        return False

def get_current_user(token: str = Depends(oauth2_scheme)):
    """Get current user from token with better error handling"""
    try:
        # Decode token
        email = decode_access_token(token)
        
        if email is None:
            logger.warning("Token decode returned None")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Find user in database
        user = users_collection.find_one({"email": email})
        
        if user is None:
            logger.warning(f"User not found for email: {email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        logger.info(f"User validated: {email}")
        return user
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error validating user: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )