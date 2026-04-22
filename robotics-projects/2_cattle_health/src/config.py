# config.py — Cattle Health Monitoring Configuration
import os
from dotenv import load_dotenv
load_dotenv()

CAMERA_INDEX              = int(os.getenv("CAMERA_INDEX", 0))
FRAME_WIDTH, FRAME_HEIGHT = 1280, 720
TARGET_FPS                = 15
PROCESS_EVERY_N_FRAMES    = 2          # Process every 2nd frame on Jetson Nano

YOLO_MODEL_PATH  = "models/yolov8n.pt"
POSE_MODEL_PATH  = "models/yolov8n-pose.pt"

ALERT_SCORE_THRESHOLD     = 60         # Send alert if health score < 60
MIN_ALERT_INTERVAL_HOURS  = 4          # Max 1 alert per animal per 4 hours

LYING_TOO_LONG_MINUTES    = 45
LOW_ACTIVITY_MINUTES      = 120
HEAT_STRESS_TEMP_C        = 35.0

# WhatsApp / Twilio
FARMER_PHONE         = os.getenv("FARMER_PHONE", "+917087884188")
TWILIO_SID           = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_TOKEN         = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_FROM          = os.getenv("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886")
SERVER_BASE_URL      = os.getenv("SERVER_BASE_URL", "http://localhost:8001")

# NPK / Environment sensor (I2C)
TEMP_SENSOR_ADDR     = 0x44           # SHT31 temperature+humidity sensor
NPK_UART_PORT        = "/dev/ttyUSB0"
NPK_BAUD             = 9600
