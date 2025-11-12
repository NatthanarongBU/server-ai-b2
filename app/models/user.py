"""
User Data Models
"""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """Base user model"""
    username: str
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """User creation model with password"""
    password: str


class User(UserBase):
    """User model with ID and metadata"""
    id: str
    disabled: bool = False
    created_at: datetime = datetime.utcnow()
    
    class Config:
        from_attributes = True


class UserInDB(User):
    """User model with hashed password for database"""
    hashed_password: str


class Token(BaseModel):
    """Access token response"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token payload data"""
    username: Optional[str] = None
    exp: Optional[datetime] = None