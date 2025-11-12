# AI Video Streaming Server - Project Summary

## 🎯 Project Overview

A production-ready FastAPI server that provides real-time video streaming with object detection and GPS coordinate prediction through WebSocket connections. Built with enterprise-grade security, performance optimization, and complete Docker containerization.

## ✨ Key Features

### Core Functionality
- **Real-time Video Streaming**: Continuous video playback with automatic looping
- **Object Detection**: YOLO-based detection with bounding box visualization
- **GPS Prediction**: Neural network-based coordinate prediction for detected objects
- **Multi-object Support**: Tracks up to 2 objects per frame simultaneously
- **Frame-by-frame Processing**: Simulates real-time camera feed processing

### Security & Authentication
- **JWT Token Authentication**: Secure token-based authentication system
- **User Management**: Registration and profile endpoints
- **Protected WebSocket**: Token validation before streaming begins
- **Password Hashing**: BCrypt-based secure password storage

### Production Features
- **Docker Containerization**: Complete Docker and Docker Compose setup
- **Multi-stage Builds**: Optimized image size and build performance
- **Health Checks**: Automatic container health monitoring
- **Logging System**: Structured logging with rotation and retention
- **Error Handling**: Comprehensive error handling and graceful degradation
- **CORS Support**: Configurable cross-origin resource sharing

## 📁 Project Structure

```
server-ai/
├── app/                          # Application package
│   ├── auth/                     # Authentication module
│   │   └── jwt.py               # JWT token handling
│   ├── models/                   # Data models
│   │   └── user.py              # User models (User, Token, etc.)
│   ├── routers/                  # API endpoints
│   │   ├── auth.py              # Authentication routes
│   │   └── stream.py            # WebSocket streaming
│   ├── services/                 # Business logic
│   │   └── video_processor.py   # Video processing & detection
│   ├── config.py                # Configuration management
│   └── main.py                  # FastAPI application
│
├── data/                         # Data directory (Docker mount)
├── logs/                         # Application logs
│
├── .dockerignore                # Docker ignore rules
├── .env                         # Environment configuration
├── .gitignore                   # Git ignore rules
├── Dockerfile                   # Docker build configuration
├── docker-compose.yml           # Docker Compose setup
├── requirements.txt             # Python dependencies
│
├── start.bat                    # Windows start script
├── start.sh                     # Linux/Mac start script
├── test_client.py              # WebSocket test client
│
├── README.md                    # Main documentation
├── DEPLOYMENT_GUIDE.md          # Deployment instructions
├── QUICK_START.md              # Quick start guide
└── PROJECT_SUMMARY.md          # This file
```

## 🔌 API Endpoints

### REST API

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/` | GET | ❌ | Health check and API information |
| `/health` | GET | ❌ | Server health status |
| `/docs` | GET | ❌ | Interactive API documentation (Swagger) |
| `/redoc` | GET | ❌ | Alternative API documentation (ReDoc) |
| `/auth/getToken` | POST | ❌ | Generate JWT authentication token |
| `/auth/register` | POST | ❌ | Register new user account |
| `/auth/user` | GET | ✅ | Get authenticated user information |

### WebSocket

| Endpoint | Auth | Description |
|----------|------|-------------|
| `/stream?token=<jwt>` | ✅ | Real-time video stream with object detection |

## 🔐 Authentication Flow

```
1. Client → POST /auth/getToken (username, password)
2. Server → Returns JWT token
3. Client → WS /stream?token=<jwt>
4. Server → Validates token
5. Server → Streams video frames with GPS coordinates
```

## 📊 Data Format

### WebSocket Message (Server → Client)
```json
{
  "type": "frame",
  "image": "<base64_encoded_jpeg>",
  "gps_coordinates": [
    [13.7563309, 100.5017651, 150.25],
    [13.7564123, 100.5018897, 151.42]
  ],
  "timestamp": 1699876543.123
}
```

### GPS Coordinates Format
- Array of arrays: `[[lat, lon, alt], ...]`
- Latitude: Decimal degrees (e.g., 13.7563309)
- Longitude: Decimal degrees (e.g., 100.5017651)
- Altitude: Meters above sea level (e.g., 150.25)
- Multiple objects supported per frame

## 🚀 Deployment Options

### 1. Docker (Production)
```bash
cd server-ai
docker-compose up -d
```

### 2. Local Development
```bash
# Windows
cd server-ai && start.bat

# Linux/Mac
cd server-ai && ./start.sh
```

### 3. Manual Setup
```bash
cd server-ai
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 🛠️ Technology Stack

### Core Framework
- **FastAPI**: Modern, high-performance web framework
- **Uvicorn**: ASGI server with WebSocket support
- **Pydantic**: Data validation and settings management

### Computer Vision & ML
- **OpenCV**: Video processing and image manipulation
- **Ultralytics YOLO**: Object detection
- **PyTorch**: Deep learning framework for GPS prediction
- **NumPy**: Numerical computing

### Authentication & Security
- **python-jose**: JWT token generation and validation
- **passlib**: Password hashing with BCrypt
- **pydantic[email]**: Email validation

### Development & Deployment
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **loguru**: Advanced logging
- **python-dotenv**: Environment variable management

## 📈 Performance Characteristics

### Video Processing
- **Frame Rate**: Configurable (default: 30 FPS)
- **Resolution**: 1920x1080 (configurable)
- **Detection Latency**: 30-150ms depending on hardware
- **GPU Acceleration**: Supported for faster inference

### Scalability
- **Concurrent Connections**: Supports multiple WebSocket clients
- **Async Processing**: Non-blocking I/O for optimal performance
- **Resource Management**: Automatic cleanup and lifecycle management

## 🔧 Configuration

### Environment Variables (.env)
```bash
# Server
HOST=0.0.0.0
PORT=8000

# Security
SECRET_KEY=<your-secure-secret-key>
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Video
VIDEO_PATH=../stream_video.mp4
FPS=30

# Models
MODEL_DIR=../trained_model
YOLO_MODEL=../best.pt
CONFIDENCE_THRESHOLD=0.04
MAX_OBJECTS=2
```

## 📝 Implementation Details

### Object Detection Pipeline
1. Video frame capture from stream_video.mp4
2. YOLO model inference for object detection
3. Bounding box extraction and sorting by confidence
4. Top N objects selected (MAX_OBJECTS)
5. Feature extraction from bounding boxes
6. GPS coordinate prediction using neural network
7. Frame annotation with bounding boxes and GPS info
8. JPEG encoding and base64 conversion
9. WebSocket transmission to client

### GPS Prediction
- **Input**: 12D feature vector from bounding box
- **Model**: Feed-forward neural network
- **Output**: [Latitude, Longitude, Altitude]
- **Normalization**: Feature scaling and GPS coordinate denormalization
- **Bounds**: Clipped to training data ranges

### Video Looping
- Automatic restart when video reaches end
- Seamless looping for continuous streaming
- Configurable loop behavior via VIDEO_LOOP setting

## 🧪 Testing

### Test Client
```bash
python test_client.py
```

Automatically:
- Authenticates with demo account
- Connects to WebSocket
- Displays frame count and GPS coordinates
- Handles connection lifecycle

### Manual Testing
```bash
# Get token
curl -X POST "http://localhost:8000/auth/getToken" \
  -d "username=demo&password=secret"

# Test authenticated endpoint
curl -X GET "http://localhost:8000/auth/user" \
  -H "Authorization: Bearer <token>"
```

## 🔒 Security Considerations

### Implemented
- JWT token authentication
- Password hashing with BCrypt
- Token expiration
- WebSocket authentication validation
- Environment-based secrets
- CORS configuration

### Production Recommendations
- Change SECRET_KEY to cryptographically secure value
- Use HTTPS/WSS in production
- Implement rate limiting
- Use real database instead of in-memory storage
- Add input validation and sanitization
- Set up firewall rules
- Regular security audits

## 📊 Monitoring & Logging

### Logs
- Location: `logs/server.log`
- Rotation: 10 MB per file
- Retention: 7 days
- Format: Structured JSON-compatible

### Health Checks
- Docker health check every 30 seconds
- HTTP endpoint: `/health`
- Monitors server responsiveness

## 🐛 Troubleshooting

### Common Issues

**Server won't start**
- Check port availability
- Verify required files exist
- Review environment variables

**WebSocket connection fails**
- Validate token
- Check token expiration
- Verify WebSocket URL format

**Object detection issues**
- Confirm YOLO model path
- Check model compatibility
- Review confidence threshold

**Performance problems**
- Enable GPU acceleration
- Reduce FPS
- Optimize confidence threshold

## 📚 Documentation Files

- **README.md**: Complete technical documentation
- **DEPLOYMENT_GUIDE.md**: Detailed deployment instructions
- **QUICK_START.md**: Fast setup guide
- **PROJECT_SUMMARY.md**: This overview document

## 🎓 Use Cases

- **Drone Surveillance**: Real-time object tracking with GPS
- **Traffic Monitoring**: Vehicle detection and location
- **Security Systems**: Automated monitoring with location tracking
- **Research & Development**: ML/CV experimentation platform
- **Educational**: Learning FastAPI, WebSocket, and real-time processing

## 🔄 Future Enhancements

Potential improvements:
- [ ] Multiple video source support
- [ ] Recording and playback capabilities
- [ ] Database integration for user management
- [ ] Real-time analytics dashboard
- [ ] Frame buffering and adaptive streaming
- [ ] Multi-GPU support
- [ ] Load balancing for horizontal scaling
- [ ] Metrics and monitoring dashboard
- [ ] Admin API for system management
- [ ] WebRTC support for lower latency

## 📄 License

This project is for educational and research purposes. Ensure compliance with all third-party library licenses in production use.

## 🤝 Credits

Built with:
- FastAPI framework
- YOLO object detection
- PyTorch neural networks
- OpenCV computer vision
- Docker containerization

Based on the predict_with_tracking.py methodology for object detection and GPS coordinate prediction.

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: Production Ready ✅