#!/bin/bash
# Start script for AI Video Streaming Server

echo "=========================================="
echo "AI Video Streaming Server - Start Script"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Create logs directory
mkdir -p logs

# Check if required files exist
echo ""
echo "Checking required files..."

if [ ! -f "../stream_video.mp4" ]; then
    echo "⚠ Warning: stream_video.mp4 not found in parent directory"
fi

if [ ! -f "../best.pt" ]; then
    echo "⚠ Warning: best.pt (YOLO model) not found in parent directory"
fi

if [ ! -d "../trained_model" ]; then
    echo "⚠ Warning: trained_model directory not found in parent directory"
fi

# Start server
echo ""
echo "Starting server..."
echo "Server will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload