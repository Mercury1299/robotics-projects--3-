# config.py — Smart Irrigation System Configuration
import os
from dotenv import load_dotenv
load_dotenv()

# GPIO Pin Mapping — Raspberry Pi 4
ZONE_CONFIG = {
    1: {"relay_pin": 17, "moisture_adc_ch": 0, "temp_gpio": 4,  "crop": "wheat",  "name": "Zone A – North Field"},
    2: {"relay_pin": 27, "moisture_adc_ch": 1, "temp_gpio": 5,  "crop": "rice",   "name": "Zone B – East Field"},
    3: {"relay_pin": 22, "moisture_adc_ch": 2, "temp_gpio": 6,  "crop": "cotton", "name": "Zone C – South Field"},
    4: {"relay_pin": 23, "moisture_adc_ch": 3, "temp_gpio": 12, "crop": "maize",  "name": "Zone D – West Field"},
}

# Crop moisture thresholds (%)
MOISTURE_THRESHOLDS = {
    "wheat":  {"min": 40, "max": 70},
    "rice":   {"min": 60, "max": 85},
    "cotton": {"min": 35, "max": 65},
    "maize":  {"min": 45, "max": 75},
}

# Scheduling
SENSOR_READ_INTERVAL_MINUTES = 15
RAIN_SKIP_THRESHOLD_MM       = 5.0
RAIN_FORECAST_HOURS          = 24

# API
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "your_api_key_here")
CITY_NAME           = os.getenv("CITY_NAME", "Jalandhar")
COUNTRY_CODE        = os.getenv("COUNTRY_CODE", "IN")

# Storage
DB_PATH         = os.getenv("DB_PATH", "data/irrigation.db")
REPORT_OUT_DIR  = "reports/output"

# Valve open durations (seconds per irrigation cycle)
VALVE_DURATION = {"wheat": 180, "rice": 300, "cotton": 150, "maize": 200}

# Litres per second for solenoid valve (for usage reporting)
LITRES_PER_SECOND = 0.08
