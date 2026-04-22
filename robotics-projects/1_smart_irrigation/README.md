# 🌾 AI-Powered Smart Irrigation Controller

> Precision farming for small farmers in Punjab — **42% water savings** field-tested across 2 acres.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Raspberry Pi](https://img.shields.io/badge/Raspberry_Pi-C51A4A?style=flat&logo=Raspberry-Pi)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=flat&logo=fastapi)
![Flutter](https://img.shields.io/badge/Flutter-02569B?style=flat&logo=flutter&logoColor=white)

## 📊 Results
| Metric | Value |
|--------|-------|
| Water savings vs flood irrigation | **42%** |
| Field test area | 2 acres |
| Daily time saved for farmer | 2–3 hours |
| Sensor polling interval | Every 15 min |
| Zones independently controlled | 4 |
| Rain-skip integration | ✅ Yes (OpenWeatherMap) |

## 🏗️ Architecture
```
Soil Sensors (×4 zones)
       │
   [ADS1115 ADC] ──► [Raspberry Pi 4]
                          │        │
                   Weather API   ML Model
                          │        │
                     GPIO Relay ◄──┘
                          │
                    Solenoid Valves (4 zones)
                          │
                    [FastAPI] ──► [Flutter App]
                    [SQLite]      (Farmer's phone)
```

## ⚙️ Hardware
| Component | Purpose |
|-----------|---------|
| Raspberry Pi 4 (4GB) | Main controller |
| Capacitive Moisture Sensor × 4 | One per zone |
| DS18B20 Temp Sensor × 4 | Soil temp per zone |
| ADS1115 16-bit ADC | Read moisture sensors via I2C |
| 4-Channel 5V Relay | Controls solenoid valves |
| 12V Solenoid Valve × 4 | Water flow per zone |

## 🚀 Quick Start
```bash
git clone https://github.com/Mercury1299/robotics-projects.git
cd robotics-projects/1_smart_irrigation

pip install -r requirements.txt

cp .env.example .env
# Add your OpenWeatherMap API key to .env

python ml/train_model.py          # Train irrigation predictor
python src/main.py                # Start controller loop
uvicorn app.backend.api:app --host 0.0.0.0 --port 8000  # Start API
```

## 📁 Structure
```
1_smart_irrigation/
├── src/
│   ├── main.py            Main control loop (runs on Pi)
│   ├── sensor_reader.py   ADS1115 + DS18B20 reader
│   ├── weather_api.py     OpenWeatherMap rain-skip logic
│   ├── valve_controller.py GPIO relay control
│   ├── database.py        SQLite helpers
│   └── config.py          All configuration
├── ml/
│   ├── train_model.py     Train Random Forest predictor
│   └── predict.py         Load model + predict duration
├── app/backend/
│   └── api.py             FastAPI REST endpoints
├── reports/
│   └── pdf_generator.py   Weekly water-usage PDF
├── requirements.txt
└── .env.example
```
