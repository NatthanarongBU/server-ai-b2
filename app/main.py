"""
FastAPI Main Application
Production-ready server with WebSocket and REST API for real-time video streaming
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
import sys
from pathlib import Path

from app.config import settings
from app.routers import auth, stream

# Configure logging
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

logger.remove()  # Remove default handler
logger.add(
    sys.stderr,
    level=settings.LOG_LEVEL,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
)
logger.add(
    settings.LOG_FILE,
    rotation="10 MB",
    retention="7 days",
    level=settings.LOG_LEVEL,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}"
)

# Initialize FastAPI app
app = FastAPI(
    title="AI Video Streaming Server",
    description="Production-ready FastAPI server with real-time object detection and GPS tracking",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for web clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize resources on startup"""
    logger.info("="*70)
    logger.info("Starting AI Video Streaming Server")
    logger.info("="*70)
    logger.info(f"Host: {settings.HOST}:{settings.PORT}")
    logger.info(f"Video: {settings.VIDEO_PATH}")
    logger.info(f"Model: {settings.MODEL_DIR}")
    logger.info(f"YOLO: {settings.YOLO_MODEL}")
    logger.info("="*70)


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup resources on shutdown"""
    logger.info("Shutting down AI Video Streaming Server")
    
    # Release video processor resources
    from app.services.video_processor import _video_processor
    if _video_processor is not None:
        _video_processor.release()
    
    logger.info("Server shutdown complete")


@app.get("/", tags=["health"])
async def root():
    """
    Root endpoint - Health check
    
    GET /
    
    Response:
        - status: Server status
        - message: Welcome message
        - version: API version
    """
    return {
        "status": "online",
        "message": "AI Video Streaming Server",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "auth": {
                "getToken": "POST /auth/getToken",
                "register": "POST /auth/register",
                "user": "GET /auth/user"
            },
            "stream": "WS /stream?token=<token>"
        }
    }


@app.get("/health", tags=["health"])
async def health_check():
    """
    Health check endpoint
    
    GET /health
    
    Response:
        - status: "healthy"
    """
    return {"status": "healthy"}


# Include routers
app.include_router(auth.router)
app.include_router(stream.router)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle uncaught exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        workers=settings.WORKERS,
        reload=settings.RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )