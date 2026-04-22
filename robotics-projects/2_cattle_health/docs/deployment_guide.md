# Deployment Guide — AI Cattle Health Monitor

## Jetson Nano Setup

### 1. Flash Jetson Nano SD Card
- Download JetPack 4.6 from NVIDIA Developer site
- Flash to 32GB+ microSD using Balena Etcher
- Boot and complete initial setup

### 2. Install Dependencies
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python packages
pip3 install ultralytics opencv-python numpy requests python-dotenv

# For SHT31 sensor (I2C)
pip3 install smbus2

# For NPK sensor (UART)
pip3 install pyserial
```

### 3. Camera Mounting in Shed
- Mount camera at 3–4 metres height, angled 30–45° downward
- Cover full feeding area and main resting area in field of view
- Use weatherproof USB camera or CSI ribbon camera
- Ensure IR illumination for night monitoring (850nm IR floodlight)

### 4. Configure and Run
```bash
cp .env.example .env
nano .env   # Add Twilio credentials + farmer phone number

# Test camera
python3 -c "import cv2; cap=cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'ERROR')"

# Start monitor (runs 24/7)
python3 src/main.py
```

### 5. Run as Systemd Service (auto-start on boot)
```bash
sudo nano /etc/systemd/system/cattle-monitor.service
```
```ini
[Unit]
Description=AI Cattle Health Monitor
After=network.target

[Service]
ExecStart=/usr/bin/python3 /home/user/robotics-projects/2_cattle_health/src/main.py
WorkingDirectory=/home/user/robotics-projects/2_cattle_health
Restart=always
User=user

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl enable cattle-monitor
sudo systemctl start cattle-monitor
```

## Twilio WhatsApp Setup
1. Sign up at https://www.twilio.com
2. Get a WhatsApp Sandbox number (free for testing)
3. Send "join [your-code]" from farmer's WhatsApp to activate
4. Add SID, Token, and numbers to `.env`
