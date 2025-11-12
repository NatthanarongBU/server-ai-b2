# Quick Start Guide - AI Video Streaming Server

## 🚀 3-Minute Setup

### Prerequisites
Ensure you have these files in the parent directory:
- `stream_video.mp4` (your video file)
- `best.pt` (YOLO model)
- `trained_model/` directory (with model files)

### Option 1: Docker (Easiest)
```bash
cd server-ai
docker-compose up -d
```
✅ Server running at http://localhost:8000

### Option 2: Local Python
```bash
cd server-ai

# Windows
start.bat

# Linux/Mac
chmod +x start.sh && ./start.sh
```

## 🧪 Test the Server

### Step 1: Get Token
```bash
curl -X POST "http://localhost:8000/auth/getToken" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=demo&password=secret"
```

Copy the `access_token` from the response.

### Step 2: Connect to Stream
```bash
# Install dependencies
pip install websockets aiohttp

# Run test client
python test_client.py
```

Or paste your token in the script and run it.

## 📱 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/docs` | GET | Interactive API docs |
| `/auth/getToken` | POST | Get JWT token |
| `/auth/user` | GET | Get user info (needs token) |
| `/stream?token=<token>` | WebSocket | Video stream |

## 🔑 Default Login
- **Username**: `demo`
- **Password**: `secret`

## 📊 WebSocket Message Format

```json
{
  "type": "frame",
  "image": "<base64_jpeg>",
  "gps_coordinates": [
    [13.7563, 100.5018, 150.0],
    [13.7564, 100.5019, 151.5]
  ],
  "timestamp": 1699876543.123
}
```

## 🛠️ Common Issues

**Port already in use?**
```bash
# Change PORT in .env file
PORT=8001
```

**Missing files?**
Check that parent directory contains:
- stream_video.mp4
- best.pt
- trained_model/

**Docker issues?**
```bash
docker-compose down
docker-compose up -d --build
```

## 📚 More Information
- Full documentation: `README.md`
- Deployment guide: `DEPLOYMENT_GUIDE.md`
- API docs: http://localhost:8000/docs

## 🎯 Next Steps
1. Visit http://localhost:8000/docs for interactive API
2. Test endpoints using Swagger UI
3. Connect WebSocket client
4. View real-time video with detections!

---
**Need help?** Check logs at `logs/server.log`