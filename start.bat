@echo off
REM Start script for AI Video Streaming Server (Windows)

echo ==========================================
echo AI Video Streaming Server - Start Script
echo ==========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/update dependencies
echo Installing dependencies...
pip install -q --upgrade pip
pip install -q -r requirements.txt

REM Create logs directory
if not exist "logs" mkdir logs

REM Check if required files exist
echo.
echo Checking required files...

if not exist "..\stream_video.mp4" (
    echo Warning: stream_video.mp4 not found in parent directory
)

if not exist "..\best.pt" (
    echo Warning: best.pt YOLO model not found in parent directory
)

if not exist "..\trained_model" (
    echo Warning: trained_model directory not found in parent directory
)

REM Start server
echo.
echo Starting server...
echo Server will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload