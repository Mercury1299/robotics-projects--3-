# 🐄 AI Cattle Health Monitoring System

> 24/7 AI surveillance on NVIDIA Jetson Nano — detects cattle illness **2–3 days before visible symptoms**.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![YOLOv8](https://img.shields.io/badge/YOLOv8-FF6F00?style=flat)
![Jetson Nano](https://img.shields.io/badge/Jetson_Nano-76B900?style=flat&logo=nvidia&logoColor=white)

## 📊 Results
| Metric | Value |
|--------|-------|
| Animals in pilot test | 12 cattle |
| Early infections caught | 4 (before visible symptoms) |
| Alert lead time | 2–3 days early |
| Detection FPS | 7.5 fps (every 2nd frame at 15fps) |
| Min alert interval | 4 hours per animal |

## 🏗️ Architecture
```
[Shed Camera]
      │
[Jetson Nano] ──► YOLOv8 Detection (class=cow)
      │                │
      │           ByteTrack (persistent IDs)
      │                │
      │         YOLOv8-Pose (17 keypoints)
      │                │
[SHT31 Sensor]  HealthScorer (0–100)
      │                │
      └───────────►  Score < 60?
                        │
                  Save photo + WhatsApp Alert → Farmer
```

## ⚙️ Hardware
| Component | Purpose |
|-----------|---------|
| NVIDIA Jetson Nano (4GB) | GPU-accelerated inference |
| USB / CSI Camera | 15fps shed surveillance |
| SHT31 (I2C) | Temperature + humidity |
| RS-485 NPK Sensor | Soil / environment nutrients |

## 🚀 Quick Start
```bash
cd robotics-projects/2_cattle_health
pip install -r requirements.txt
cp .env.example .env     # fill in Twilio credentials
python src/main.py
```

## 📁 Structure
```
2_cattle_health/
├── src/
│   ├── main.py           Main loop (capture → detect → score → alert)
│   ├── tracker.py        YOLOv8 + ByteTrack per-animal tracker
│   ├── health_scorer.py  Behavior + sensor → health score 0–100
│   ├── sensor_reader.py  SHT31 temperature/humidity reader
│   └── config.py         All configuration
├── alerts/
│   └── alert_system.py   WhatsApp via Twilio
├── requirements.txt
└── .env.example
```

## 📋 Health Score Breakdown
| Factor | Deduction |
|--------|-----------|
| Lying >45 min continuously | up to -30 pts |
| Limping detected | -30 pts |
| Low activity for 2+ hours | -20 pts |
| Heat stress (>35°C) | up to -10 pts |
| Head drooping posture | -15 pts |

Score ≥ 80 = Healthy · 60–79 = Monitor · 40–59 = Concerning · <40 = Urgent
