"""
Authentication Routes
Endpoints for user registration and token generation
"""
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.models.user import Token, UserCreate, User
from app.auth.jwt import (
    authenticate_user,
    create_access_token,
    register_user,
    get_current_active_user,
)
from app.config import settings
from loguru import logger

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/getToken", response_model=Token, status_code=status.HTTP_200_OK)
async def get_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Generate access token for user authentication
    
    POST /auth/getToken
    
    Request Body (form-data):
        - username: str
        - password: str
    
    Response:
        - access_token: JWT token
        - token_type: "bearer"
    
    Example:
        curl -X POST "http://localhost:8000/auth/getToken" \\
             -H "Content-Type: application/x-www-form-urlencoded" \\
             -d "username=demo&password=secret"
    """
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        logger.warning(f"Failed login attempt for user: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    logger.info(f"Token generated for user: {user.username}")
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """
    Register a new user
    
    POST /auth/register
    
    Request Body (JSON):
        - username: str
        - password: str
        - email: str (optional)
        - full_name: str (optional)
    
    Response:
        - User object without password
    
    Example:
        curl -X POST "http://localhost:8000/auth/register" \\
             -H "Content-Type: application/json" \\
             -d '{"username":"newuser","password":"pass123","email":"user@example.com"}'
    """
    try:
        user = register_user(
            username=user_data.username,
            password=user_data.password,
            email=user_data.email,
            full_name=user_data.full_name
        )
        logger.info(f"New user registered: {user.username}")
        return user
    except HTTPException as e:
        logger.error(f"Registration failed: {e.detail}")
        raise e


@router.get("/user", response_model=User)
async def get_user_info(current_user: User = Depends(get_current_active_user)):
    """
    Get authenticated user information
    
    GET /auth/user
    
    Headers:
        - Authorization: Bearer <token>
    
    Response:
        - User object with profile information
    
    Example:
        curl -X GET "http://localhost:8000/auth/user" \\
             -H "Authorization: Bearer <your_token_here>"
    """
    logger.info(f"User info requested for: {current_user.username}")
    return current_user