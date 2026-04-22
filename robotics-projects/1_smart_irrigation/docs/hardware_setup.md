# Hardware Setup — Smart Irrigation Controller

## Shopping List
| Component | Model | Buy From |
|-----------|-------|----------|
| Raspberry Pi 4 | 4GB RAM | Robu.in / Amazon India |
| Capacitive Soil Moisture Sensor | v1.2 | Robu.in (×4) |
| DS18B20 Waterproof Temp Sensor | – | Amazon India (×4) |
| ADS1115 16-bit ADC Module | – | Robu.in |
| 4-Channel 5V Relay Module | – | Robu.in |
| 12V Solenoid Valve | 1/2 inch | Amazon India (×4) |
| 12V 2A Power Supply | – | Local electronics |
| Jumper Wires | Male-Female | Any |
| Waterproof Project Box | – | Local |

## Wiring Summary
```
ADS1115 (I2C) → Raspberry Pi 4
  VDD  → 3.3V (Pin 1)
  GND  → GND  (Pin 6)
  SCL  → GPIO3/SCL (Pin 5)
  SDA  → GPIO2/SDA (Pin 3)
  A0–A3 → Moisture Sensors (one per zone)

DS18B20 (1-Wire) per zone:
  VCC  → 3.3V
  GND  → GND
  DATA → GPIO4 (Zone1), GPIO5 (Zone2), GPIO6 (Zone3), GPIO12 (Zone4)
  (4.7kΩ pull-up between DATA and VCC)

Relay Module:
  VCC  → 5V (Pin 2)
  GND  → GND
  IN1  → GPIO17 (Zone 1 valve)
  IN2  → GPIO27 (Zone 2 valve)
  IN3  → GPIO22 (Zone 3 valve)
  IN4  → GPIO23 (Zone 4 valve)
  
Solenoid Valves → 12V via relay COM/NO terminals
```

## Software Setup on Raspberry Pi
```bash
# Enable I2C and 1-Wire
sudo raspi-config → Interface Options → I2C → Enable
sudo raspi-config → Interface Options → 1-Wire → Enable
sudo reboot

# Install dependencies
pip install -r requirements.txt

# Add API key
cp .env.example .env
nano .env   # Add your OpenWeatherMap API key

# Train model
python ml/train_model.py

# Start system (runs forever)
python src/main.py

# Optional: Run as service on boot
sudo cp docs/irrigation.service /etc/systemd/system/
sudo systemctl enable irrigation
sudo systemctl start irrigation
```
