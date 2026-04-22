# config.py — Pothole Detection System Configuration
import os
from dotenv import load_dotenv
load_dotenv()

# Camera
CAMERA_INDEX  = int(os.getenv("CAMERA_INDEX", 0))
FRAME_WIDTH   = 640
FRAME_HEIGHT  = 480
TARGET_FPS    = 15

# Model
MODEL_PATH    = "models/mobilenet_ssd.caffemodel"
PROTO_PATH    = "models/mobilenet_ssd.prototxt"
CONFIDENCE_THRESHOLD = 0.45    # Min detection confidence
POTHOLE_CLASS_ID     = 1       # class ID in custom-trained model

# GPS
GPS_PORT      = os.getenv("GPS_PORT", "/dev/ttyUSB0")
GPS_BAUD      = 9600
GPS_TIMEOUT   = 2.0

# Storage
DB_PATH       = os.getenv("DB_PATH", "data/potholes.db")
UPLOAD_URL    = os.getenv("UPLOAD_URL", "http://localhost:5000/upload")
UPLOAD_INTERVAL_SECONDS = 30   # Batch upload every 30s

# Severity thresholds (contour area in pixels)
SEVERITY = {
    "minor":    (500,   2000),
    "moderate": (2000,  8000),
    "severe":   (8000,  999999),
}
