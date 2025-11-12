# AI Video Streaming Server

Production-ready FastAPI server with WebSocket and REST API capabilities for real-time video streaming with object detection and GPS tracking.

## Features

- **Real-time Video Streaming**: WebSocket-based streaming with looping video playback
- **Object Detection**: YOLO-based object detection with bounding box visualization
- **GPS Prediction**: Neural network-based GPS coordinate prediction for detected objects
- **JWT Authentication**: Secure token-based authentication system
- **REST API**: User management and token generation endpoints
- **Docker Support**: Complete containerization with Docker Compose
- **Production Ready**: Logging, health checks, and error handling

## Architecture

```
server-ai/
├── app/
│   ├── auth/           # Authentication (JWT)
│   ├── models/         # Pydantic models
│   ├── routers/        # API routes
│   ├── services/       # Business logic (video processing)
│   ├── config.py       # Configuration management
│   └── main.py         # FastAPI application
├── data/               # Data directory (videos, models)
├── logs/               # Application logs
├── Dockerfile          # Docker configuration
├── docker-compose.yml  # Docker Compose setup
├── requirements.txt    # Python dependencies
├── .env               # Environment variables
└── README.md          # This file
```

## Requirements

### Local Development
- Python 3.10+
- CUDA-compatible GPU (optional, for faster inference)
- Trained model files (in `../trained_model/`)
- YOLO model (`../best.pt`)
- Video file (`../stream_video.mp4`)

### Docker Deployment
- Docker 20.10+
- Docker Compose 1.29+

### Raspberry Pi 5
- **Hardware**: Raspberry Pi 5 (4GB or 8GB RAM recommended)
- **OS**: Raspberry Pi OS 64-bit (Bookworm or later)
- **Storage**: 32GB+ microSD card (Class 10 or better)
- **Cooling**: Active cooling recommended for AI workloads
- **Network**: Ethernet connection recommended
- See **[RASPBERRY_PI_DEPLOYMENT.md](RASPBERRY_PI_DEPLOYMENT.md)** for complete setup guide

## Quick Start

### Raspberry Pi 5 Deployment

**For Raspberry Pi 5 users**, see the dedicated deployment guide:
📘 **[RASPBERRY_PI_DEPLOYMENT.md](RASPBERRY_PI_DEPLOYMENT.md)** - Complete step-by-step guide for ARM64 deployment

Quick start on Raspberry Pi 5:
```bash
# Clone repository
git clone <repository-url> ai-video-server
cd ai-video-server

# Configure environment
cp .env.example .env
nano .env  # Edit configuration

# Start with optimized script
chmod +x start-rpi.sh
./start-rpi.sh
```

The Docker configuration has been optimized for Raspberry Pi 5 with:
- ARM64-compatible Python packages
- CPU-only PyTorch (optimized for ARM)
- opencv-python-headless (lightweight)
- Resource limits tailored for RPi5
- Multi-threaded optimization

### Method 1: Docker (Recommended)

1. **Prepare Required Files**
   ```bash
   # Ensure these files exist in parent directory:
   # - stream_video.mp4 (your video file)
   # - best.pt (YOLO model)
   # - trained_model/ (containing model.pth, config.json, etc.)
   ```

2. **Update Environment Variables**
   ```bash
   cd server-ai
   # Edit .env file and update SECRET_KEY
   nano .env
   ```

3. **Build and Run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

4. **Verify Server is Running**
   ```bash
   curl http://localhost:8000/health
   ```

5. **Access API Documentation**
   - Open browser: http://localhost:8000/docs
   - Interactive API documentation with Swagger UI

### Method 2: Local Development

1. **Create Virtual Environment**
   ```bash
   cd server-ai
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   ```bash
   # Edit .env file
   # Update paths to point to your model files
   nano .env
   ```

4. **Run Server**
   ```bash
   # Development mode with auto-reload
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   
   # Or run directly
   python app/main.py
   ```

## API Endpoints

### Health Check
```bash
GET /
GET /health
```

### Authentication

#### Register New User
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123",
    "email": "user@example.com",
    "full_name": "Test User"
  }'
```

#### Get Authentication Token (POST /auth/getToken)
```bash
curl -X POST "http://localhost:8000/auth/getToken" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=demo&password=secret"
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Default Demo Account:**
- Username: `demo`
- Password: `secret`

#### Get User Information (GET /auth/user)
```bash
curl -X GET "http://localhost:8000/auth/user" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### WebSocket Streaming

#### Connect to Video Stream (WS /stream)

**JavaScript Example:**
```javascript
const token = "YOUR_JWT_TOKEN";
const ws = new WebSocket(`ws://localhost:8000/stream?token=${token}`);

ws.onopen = () => {
    console.log('Connected to video stream');
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    
    if (data.type === 'frame') {
        // Display video frame
        const img = document.getElementById('video');
        img.src = 'data:image/jpeg;base64,' + data.image;
        
        // Process GPS coordinates
        console.log('GPS Coordinates:', data.gps_coordinates);
        // Format: [[lat1, lon1, alt1], [lat2, lon2, alt2], ...]
    }
};

ws.onerror = (error) => {
    console.error('WebSocket error:', error);
};

ws.onclose = () => {
    console.log('Disconnected from video stream');
};
```

**Python Example:**
```python
import websockets
import asyncio
import json
import base64
from PIL import Image
import io

async def stream_video():
    token = "YOUR_JWT_TOKEN"
    uri = f"ws://localhost:8000/stream?token={token}"
    
    async with websockets.connect(uri) as websocket:
        while True:
            message = await websocket.recv()
            data = json.loads(message)
            
            if data['type'] == 'frame':
                # Decode and display image
                img_bytes = base64.b64decode(data['image'])
                img = Image.open(io.BytesIO(img_bytes))
                img.show()
                
                # Process GPS coordinates
                print(f"GPS: {data['gps_coordinates']}")

asyncio.run(stream_video())
```

**Message Format:**
```json
{
  "type": "frame",
  "image": "<base64_encoded_jpeg>",
  "gps_coordinates": [
    [13.7563, 100.5018, 150.0],
    [13.7564, 100.5019, 151.5]
  ],
  "timestamp": 1699876543.123
}
```

## Configuration

### Environment Variables (.env)

```bash
# Server Configuration
HOST=0.0.0.0
PORT=8000
WORKERS=1
RELOAD=False

# Security (IMPORTANT: Change in production!)
SECRET_KEY=your-secret-key-change-in-production-must-be-at-least-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Video Configuration
VIDEO_PATH=../stream_video.mp4
VIDEO_LOOP=True
FPS=30

# Model Configuration
MODEL_DIR=../trained_model
YOLO_MODEL=../best.pt
CONFIDENCE_THRESHOLD=0.04
MAX_OBJECTS=2

# Image Processing
IMAGE_WIDTH=1920
IMAGE_HEIGHT=1080

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/server.log
```

### Docker Volume Mounts

The docker-compose.yml mounts these volumes:
- `../stream_video.mp4` → `/app/data/stream_video.mp4`
- `../trained_model/` → `/app/data/trained_model/`
- `../best.pt` → `/app/data/best.pt`
- `./logs/` → `/app/logs/`

Update paths in `.env` for Docker:
```bash
VIDEO_PATH=/app/data/stream_video.mp4
MODEL_DIR=/app/data/trained_model
YOLO_MODEL=/app/data/best.pt
```

## Production Deployment

### Security Best Practices

1. **Generate Secure SECRET_KEY**
   ```python
   import secrets
   print(secrets.token_urlsafe(32))
   ```

2. **Use HTTPS for Production**
   - Configure reverse proxy (nginx)
   - Obtain SSL certificates (Let's Encrypt)

3. **Implement Rate Limiting**
   - Add middleware for API rate limiting
   - Protect against DDoS attacks

4. **Use Real Database**
   - Replace in-memory user storage
   - Use PostgreSQL or MySQL

5. **Environment Isolation**
   - Use different .env files for dev/prod
   - Never commit .env to version control

### Docker Production Setup

1. **Update docker-compose.yml for production:**
   ```yaml
   services:
     ai-video-server:
       restart: always
       environment:
         - LOG_LEVEL=WARNING
       deploy:
         resources:
           limits:
             cpus: '2'
             memory: 4G
   ```

2. **Add nginx reverse proxy:**
   - Uncomment nginx service in docker-compose.yml
   - Configure SSL certificates

3. **Enable GPU support (if available):**
   ```yaml
   services:
     ai-video-server:
       deploy:
         resources:
           reservations:
             devices:
               - driver: nvidia
                 count: 1
                 capabilities: [gpu]
   ```

## Monitoring and Logging

### View Logs

**Docker:**
```bash
docker-compose logs -f ai-video-server
```

**Local:**
```bash
tail -f logs/server.log
```

### Health Check
```bash
# Manual check
curl http://localhost:8000/health

# Docker health status
docker ps
```

### Metrics
- Check container stats: `docker stats ai-video-streaming-server`
- Monitor CPU/Memory usage
- Track API response times

## Troubleshooting

### Common Issues

**1. Server won't start**
- Check if port 8000 is available
- Verify all required files exist (video, models)
- Check logs: `docker-compose logs`

**2. WebSocket connection fails**
- Verify token is valid
- Check CORS settings
- Ensure WebSocket URL is correct

**3. Object detection not working**
- Verify YOLO model path
- Check model compatibility
- Review logs for errors

**4. Out of memory errors**
- Reduce FPS or MAX_OBJECTS
- Use smaller video resolution
- Increase Docker memory limits

**5. Slow performance**
- Enable GPU acceleration
- Reduce confidence threshold
- Optimize video encoding quality

## Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/
```

### Code Style
```bash
# Format code
black app/

# Lint
flake8 app/
```

### Adding New Features
1. Create feature branch
2. Implement changes in appropriate module
3. Add tests
4. Update documentation
5. Submit pull request

## API Documentation

Full interactive API documentation available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Performance Optimization

### Tips for Better Performance
1. **Use GPU for inference** - 10-20x faster than CPU
2. **Adjust FPS** - Lower FPS reduces CPU usage
3. **Optimize confidence threshold** - Higher threshold = fewer detections
4. **Enable compression** - Compress frames before sending
5. **Use CDN** - For high-traffic deployments

## License

This project is for educational and research purposes.

## Support

For issues and questions:
- Check logs: `logs/server.log`
- Review API docs: http://localhost:8000/docs
- Check GitHub issues

## Changelog

### Version 1.0.0 (2024)
- Initial release
- FastAPI server with WebSocket streaming
- JWT authentication
- Object detection with YOLO
- GPS coordinate prediction
- Docker containerization
- Complete production setup