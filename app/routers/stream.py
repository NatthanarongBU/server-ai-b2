"""
WebSocket Video Streaming Route
Real-time video streaming with object detection and GPS coordinates
"""
import base64
import json
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Optional
import cv2
import numpy as np
from loguru import logger
from app.services.video_processor import get_video_processor
from app.auth.jwt import get_user
from jose import jwt, JWTError
from app.config import settings

router = APIRouter(tags=["streaming"])


class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept and register new connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New WebSocket connection. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove connection from active list"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Remaining: {len(self.active_connections)}")
    
    async def send_frame(self, websocket: WebSocket, frame: np.ndarray, 
                        gps_coordinates: list):
        """
        Send frame and GPS data to client
        
        Args:
            websocket: WebSocket connection
            frame: Processed video frame
            gps_coordinates: List of [lat, lon, alt] for detected objects
        """
        try:
            # Encode frame to JPEG
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            frame_base64 = base64.b64encode(buffer).decode('utf-8')
            
            # Prepare message
            message = {
                "type": "frame",
                "image": frame_base64,
                "gps_coordinates": gps_coordinates,
                "timestamp": asyncio.get_event_loop().time()
            }
            
            # Send as JSON
            await websocket.send_json(message)
            
        except Exception as e:
            logger.error(f"Error sending frame: {e}")
            raise


manager = ConnectionManager()


def verify_websocket_token(token: str) -> Optional[str]:
    """
    Verify JWT token for WebSocket authentication
    
    Args:
        token: JWT token string
        
    Returns:
        Username if valid, None otherwise
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
        
        # Verify user exists
        user = get_user(username)
        if user is None or user.disabled:
            return None
        
        return username
    except JWTError as e:
        logger.warning(f"Token verification failed: {e}")
        return None


@router.websocket("/stream")
async def websocket_stream(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    WebSocket endpoint for real-time video streaming with object detection
    
    WS /stream?token=<your_jwt_token>
    
    Query Parameters:
        - token: JWT access token for authentication
    
    Message Format (Server -> Client):
        {
            "type": "frame",
            "image": "<base64_encoded_jpeg>",
            "gps_coordinates": [[lat1, lon1, alt1], [lat2, lon2, alt2], ...],
            "timestamp": <float>
        }
    
    Example (JavaScript):
        const token = "your_jwt_token";
        const ws = new WebSocket(`ws://localhost:8000/stream?token=${token}`);
        
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.type === 'frame') {
                // Display image: data.image (base64)
                // Process GPS: data.gps_coordinates
            }
        };
    
    Example (Python):
        import websockets
        import asyncio
        import json
        
        async def stream():
            uri = f"ws://localhost:8000/stream?token={token}"
            async with websockets.connect(uri) as ws:
                while True:
                    message = await ws.recv()
                    data = json.loads(message)
                    print(f"GPS: {data['gps_coordinates']}")
        
        asyncio.run(stream())
    """
    
    # Verify authentication token
    if not token:
        await websocket.close(code=1008, reason="Authentication token required")
        logger.warning("WebSocket connection rejected: No token provided")
        return
    
    username = verify_websocket_token(token)
    if not username:
        await websocket.close(code=1008, reason="Invalid or expired token")
        logger.warning("WebSocket connection rejected: Invalid token")
        return
    
    # Accept connection
    await manager.connect(websocket)
    logger.info(f"WebSocket authenticated for user: {username}")
    
    # Get video processor
    video_processor = get_video_processor()
    
    try:
        # Send initial connection confirmation
        await websocket.send_json({
            "type": "connected",
            "message": "Video stream connected",
            "user": username
        })
        
        # Stream video frames
        frame_delay = 1.0 / settings.FPS  # Delay between frames based on FPS
        
        while True:
            # Get next processed frame
            result = await video_processor.get_next_frame()
            
            if result is None:
                # End of stream
                await websocket.send_json({
                    "type": "end",
                    "message": "Video stream ended"
                })
                break
            
            frame, gps_coordinates = result
            
            # Send frame and GPS data to client
            await manager.send_frame(websocket, frame, gps_coordinates)
            
            # Control frame rate
            await asyncio.sleep(frame_delay)
            
            # Check if client sent any message (for keepalive or disconnect)
            try:
                # Non-blocking receive with timeout
                message = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=0.001
                )
                
                # Handle client messages if needed
                if message == "ping":
                    await websocket.send_json({"type": "pong"})
                elif message == "stop":
                    logger.info(f"Client requested stop: {username}")
                    break
                    
            except asyncio.TimeoutError:
                # No message from client, continue streaming
                pass
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {username}")
    except Exception as e:
        logger.error(f"WebSocket error for {username}: {e}")
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e)
            })
        except:
            pass
    finally:
        manager.disconnect(websocket)
        logger.info(f"WebSocket connection closed for: {username}")