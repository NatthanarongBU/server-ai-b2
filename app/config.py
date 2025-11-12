"""
Configuration Management
Load environment variables and provide application configuration
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 1
    RELOAD: bool = False
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # Video Configuration
    VIDEO_PATH: str = "../stream_video.mp4"
    VIDEO_LOOP: bool = True
    FPS: int = 30
    
    # Model Configuration
    MODEL_DIR: str = "../trained_model"
    YOLO_MODEL: str = "../best.pt"
    CONFIDENCE_THRESHOLD: float = 0.04
    MAX_OBJECTS: int = 2
    
    # Image Processing
    IMAGE_WIDTH: int = 1920
    IMAGE_HEIGHT: int = 1080
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/server.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    Use lru_cache to create singleton
    """
    return Settings()


# Export settings instance
settings = get_settings()