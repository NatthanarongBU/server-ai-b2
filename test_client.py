"""
Test Client for AI Video Streaming Server
Connects to WebSocket and displays received frames and GPS coordinates
"""
import asyncio
import websockets
import json
import base64
from PIL import Image
import io
import sys
from datetime import datetime

# Configuration
SERVER_URL = "ws://localhost:8000/stream"
TOKEN = None  # Set this or pass as command line argument


async def test_stream(token: str):
    """
    Connect to video stream and display frames/GPS
    
    Args:
        token: JWT authentication token
    """
    uri = f"{SERVER_URL}?token={token}"
    
    print("="*70)
    print("AI Video Stream Test Client")
    print("="*70)
    print(f"Connecting to: {uri}")
    print()
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✓ Connected to server")
            print("Receiving frames...\n")
            
            frame_count = 0
            
            while True:
                try:
                    # Receive message
                    message = await websocket.recv()
                    data = json.loads(message)
                    
                    if data['type'] == 'connected':
                        print(f"✓ Authenticated as user: {data['user']}")
                        print()
                    
                    elif data['type'] == 'frame':
                        frame_count += 1
                        
                        # Process GPS coordinates
                        gps_coords = data['gps_coordinates']
                        timestamp = data['timestamp']
                        
                        # Display frame info
                        print(f"Frame #{frame_count} | Time: {datetime.now().strftime('%H:%M:%S')}")
                        print(f"  Objects detected: {len(gps_coords)}")
                        
                        for idx, (lat, lon, alt) in enumerate(gps_coords, 1):
                            print(f"  Object {idx}: Lat={lat:.6f}, Lon={lon:.6f}, Alt={alt:.1f}m")
                        
                        # Optional: Save frames to disk
                        # img_bytes = base64.b64decode(data['image'])
                        # img = Image.open(io.BytesIO(img_bytes))
                        # img.save(f"frame_{frame_count:04d}.jpg")
                        
                        print()
                    
                    elif data['type'] == 'end':
                        print(f"✓ Stream ended: {data['message']}")
                        break
                    
                    elif data['type'] == 'error':
                        print(f"✗ Error: {data['message']}")
                        break
                    
                    # Send keepalive ping every 30 frames
                    if frame_count % 30 == 0:
                        await websocket.send("ping")
                
                except websockets.exceptions.ConnectionClosed:
                    print("\n✗ Connection closed by server")
                    break
                except KeyboardInterrupt:
                    print("\n✓ Stopping stream...")
                    await websocket.send("stop")
                    break
    
    except websockets.exceptions.InvalidStatusCode as e:
        print(f"✗ Connection failed: {e}")
        print("  Check if token is valid and server is running")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n" + "="*70)
    print(f"Total frames received: {frame_count}")
    print("="*70)


async def get_token(username: str = "demo", password: str = "secret") -> str:
    """
    Get authentication token from server
    
    Args:
        username: Username
        password: Password
        
    Returns:
        JWT token
    """
    import aiohttp
    
    async with aiohttp.ClientSession() as session:
        url = "http://localhost:8000/auth/getToken"
        data = {"username": username, "password": password}
        
        async with session.post(url, data=data) as response:
            if response.status == 200:
                result = await response.json()
                return result['access_token']
            else:
                raise Exception(f"Failed to get token: {response.status}")


async def main():
    """Main function"""
    token = TOKEN
    
    # Get token from command line or fetch from server
    if len(sys.argv) > 1:
        token = sys.argv[1]
    
    if not token:
        print("No token provided. Attempting to get token with demo account...")
        try:
            token = await get_token()
            print(f"✓ Token obtained: {token[:20]}...\n")
        except Exception as e:
            print(f"✗ Failed to get token: {e}")
            print("\nUsage:")
            print("  python test_client.py <token>")
            print("  or set TOKEN variable in script")
            return
    
    await test_stream(token)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nTest client stopped by user")