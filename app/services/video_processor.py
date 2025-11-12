"""
Video Processing Service with Object Detection
Based on predict_with_tracking.py methodology
"""
import cv2
import numpy as np
import torch
import torch.nn as nn
import json
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from loguru import logger
from ultralytics import YOLO
import asyncio
from app.config import settings


class FeatureExtractor:
    """Extract features from bounding box for GPS prediction"""
    
    def __init__(self, image_width: int = 1920, image_height: int = 1080):
        self.image_width = image_width
        self.image_height = image_height
        self.center_x = image_width / 2
        self.center_y = image_height / 2
    
    def extract(self, center_x: int, center_y: int, width: int, height: int) -> np.ndarray:
        """Extract 12D feature vector from bounding box"""
        feat = [
            float(center_x), float(center_y), float(width), float(height),
            center_x / self.image_width, center_y / self.image_height,
            width / self.image_width, height / self.image_height,
            (center_x - self.center_x) / self.center_x,
            (center_y - self.center_y) / self.center_y,
            np.sqrt(((center_x - self.center_x) / self.center_x)**2 + 
                   ((center_y - self.center_y) / self.center_y)**2),
            1.0 / (width * height + 1.0)
        ]
        return np.array(feat, dtype=np.float32)


class Transformer:
    """Handle GPS coordinate normalization and denormalization"""
    
    def __init__(self, bounds: Dict):
        self.bounds = bounds
    
    def inverse(self, normalized: np.ndarray) -> np.ndarray:
        """Denormalize and clip to bounds"""
        orig = np.zeros_like(normalized, dtype=np.float32)
        orig[:, 0] = normalized[:, 0] * (self.bounds['lat_max'] - self.bounds['lat_min']) + self.bounds['lat_min']
        orig[:, 1] = normalized[:, 1] * (self.bounds['lon_max'] - self.bounds['lon_min']) + self.bounds['lon_min']
        orig[:, 2] = normalized[:, 2] * (self.bounds['alt_max'] - self.bounds['alt_min']) + self.bounds['alt_min']
        
        # Clip to training bounds
        orig[:, 0] = np.clip(orig[:, 0], self.bounds['lat_min'], self.bounds['lat_max'])
        orig[:, 1] = np.clip(orig[:, 1], self.bounds['lon_min'], self.bounds['lon_max'])
        orig[:, 2] = np.clip(orig[:, 2], self.bounds['alt_min'], self.bounds['alt_max'])
        return orig


class DroneRegressor(nn.Module):
    """Neural network for GPS coordinate prediction"""
    
    def __init__(self, input_dim: int = 12):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(input_dim, 128), nn.BatchNorm1d(128), nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(128, 256), nn.BatchNorm1d(256), nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(256, 128), nn.BatchNorm1d(128), nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(128, 3), nn.Sigmoid()
        )
    
    def forward(self, x):
        return self.network(x)


class VideoProcessor:
    """
    Process video stream with object detection and GPS prediction
    Continuously loops video and detects objects in each frame
    """
    
    def __init__(self):
        """Initialize video processor with models and configuration"""
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        logger.info(f"Using device: {self.device}")
        
        # Load configuration
        model_dir = Path(settings.MODEL_DIR)
        with open(model_dir / 'config.json', 'r') as f:
            self.config = json.load(f)
        
        # Load YOLO model for object detection
        logger.info(f"Loading YOLO model from {settings.YOLO_MODEL}")
        self.yolo_model = YOLO(settings.YOLO_MODEL)
        
        # Load GPS regression model
        logger.info(f"Loading GPS regression model from {model_dir}")
        self.gps_model = DroneRegressor()
        self.gps_model.load_state_dict(
            torch.load(model_dir / 'model.pth', map_location=self.device, weights_only=False)
        )
        self.gps_model = self.gps_model.to(self.device)
        self.gps_model.eval()
        
        # Load normalization parameters
        self.feature_mean = np.load(model_dir / 'feature_mean.npy')
        self.feature_std = np.load(model_dir / 'feature_std.npy')
        
        # Load transformer for GPS coordinates
        with open(model_dir / 'transformer.json', 'r') as f:
            bounds = json.load(f)
        self.transformer = Transformer(bounds)
        
        # Initialize feature extractor
        self.feature_extractor = FeatureExtractor(
            image_width=settings.IMAGE_WIDTH,
            image_height=settings.IMAGE_HEIGHT
        )
        
        # Video capture
        self.video_path = settings.VIDEO_PATH
        self.cap = None
        self.frame_count = 0
        self.fps = settings.FPS
        
        logger.info("Video processor initialized successfully")
    
    def _init_capture(self) -> bool:
        """Initialize video capture"""
        if self.cap is not None:
            self.cap.release()
        
        self.cap = cv2.VideoCapture(self.video_path)
        if not self.cap.isOpened():
            logger.error(f"Failed to open video: {self.video_path}")
            return False
        
        self.frame_count = 0
        logger.info(f"Video capture initialized: {self.video_path}")
        return True
    
    def detect_objects(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect objects in frame using YOLO
        
        Args:
            frame: Input frame (BGR)
            
        Returns:
            List of bounding boxes [x_min, y_min, x_max, y_max]
        """
        results = self.yolo_model(frame, conf=settings.CONFIDENCE_THRESHOLD, verbose=False)
        
        bboxes = []
        if len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            
            # Sort by confidence and take top MAX_OBJECTS
            if len(boxes) > settings.MAX_OBJECTS:
                confidences = results[0].boxes.conf.cpu().numpy()
                top_indices = np.argsort(confidences)[-settings.MAX_OBJECTS:]
                boxes = boxes[top_indices]
            
            for box in boxes:
                x_min, y_min, x_max, y_max = box
                bboxes.append((int(x_min), int(y_min), int(x_max), int(y_max)))
        
        return bboxes
    
    def predict_gps(self, bbox: Tuple[int, int, int, int]) -> List[float]:
        """
        Predict GPS coordinates for detected object
        
        Args:
            bbox: Bounding box [x_min, y_min, x_max, y_max]
            
        Returns:
            [Latitude, Longitude, Altitude]
        """
        x_min, y_min, x_max, y_max = bbox
        center_x = (x_min + x_max) / 2
        center_y = (y_min + y_max) / 2
        width = x_max - x_min
        height = y_max - y_min
        
        # Extract features
        features = self.feature_extractor.extract(
            int(center_x), int(center_y), int(width), int(height)
        )
        
        # Normalize features
        features = (features - self.feature_mean) / self.feature_std
        features_tensor = torch.from_numpy(features).float().unsqueeze(0).to(self.device)
        
        # Predict GPS (normalized [0, 1])
        with torch.no_grad():
            pred_norm = self.gps_model(features_tensor).cpu().numpy()
        
        # Denormalize
        pred_orig = self.transformer.inverse(pred_norm)
        
        return [float(pred_orig[0, 0]), float(pred_orig[0, 1]), float(pred_orig[0, 2])]
    
    def draw_bboxes(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes and GPS info on frame
        
        Args:
            frame: Input frame
            detections: List of detection dicts with bbox and gps
            
        Returns:
            Frame with drawn bounding boxes
        """
        frame_copy = frame.copy()
        
        for idx, det in enumerate(detections):
            x_min, y_min, x_max, y_max = det['bbox']
            lat, lon, alt = det['gps']
            
            # Draw bounding box
            color = (0, 255, 0) if idx == 0 else (0, 165, 255)  # Green for first, Orange for second
            cv2.rectangle(frame_copy, (x_min, y_min), (x_max, y_max), color, 2)
            
            # Draw object ID
            label = f"Object {idx + 1}"
            cv2.putText(frame_copy, label, (x_min, y_min - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Draw GPS coordinates
            gps_text = f"GPS: {lat:.6f}, {lon:.6f}, {alt:.1f}m"
            cv2.putText(frame_copy, gps_text, (x_min, y_max + 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        return frame_copy
    
    async def get_next_frame(self) -> Optional[Tuple[np.ndarray, List[List[float]]]]:
        """
        Get next processed frame with detections
        
        Returns:
            Tuple of (processed_frame, gps_coordinates_list) or None if error
            gps_coordinates format: [[lat, lon, alt], ...]
        """
        # Initialize capture if needed
        if self.cap is None or not self.cap.isOpened():
            if not self._init_capture():
                return None
        
        ret, frame = self.cap.read()
        
        # Loop video if enabled
        if not ret:
            if settings.VIDEO_LOOP:
                logger.info("End of video reached, looping...")
                if not self._init_capture():
                    return None
                ret, frame = self.cap.read()
            else:
                logger.info("End of video reached")
                return None
        
        if not ret:
            return None
        
        self.frame_count += 1
        
        # Detect objects
        bboxes = self.detect_objects(frame)
        
        # Predict GPS for each detected object
        detections = []
        gps_coordinates = []
        
        for bbox in bboxes:
            gps = self.predict_gps(bbox)
            detections.append({
                'bbox': bbox,
                'gps': gps
            })
            gps_coordinates.append(gps)
        
        # Draw bounding boxes on frame
        processed_frame = self.draw_bboxes(frame, detections)
        
        return processed_frame, gps_coordinates
    
    def release(self):
        """Release video capture resources"""
        if self.cap is not None:
            self.cap.release()
            logger.info("Video capture released")
    
    def __del__(self):
        """Cleanup on deletion"""
        self.release()


# Singleton instance
_video_processor: Optional[VideoProcessor] = None


def get_video_processor() -> VideoProcessor:
    """Get or create video processor singleton"""
    global _video_processor
    if _video_processor is None:
        _video_processor = VideoProcessor()
    return _video_processor