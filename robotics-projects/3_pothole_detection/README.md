# 🚗 AI Pothole Detection & Road Damage Reporting System

> Mountable on any bicycle or vehicle — detects road damage at **15fps**, GPS-tags every pothole, builds a **city-wide heatmap** for municipalities.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Raspberry Pi](https://img.shields.io/badge/Raspberry_Pi-C51A4A?style=flat&logo=Raspberry-Pi)
![OpenCV](https://img.shields.io/badge/OpenCV-27338e?style=flat&logo=OpenCV&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat&logo=flask&logoColor=white)

## 📊 Results
| Metric | Value |
|--------|-------|
| Detection speed | 15 fps real-time |
| Detection model | MobileNet SSD (custom) |
| Fallback | OpenCV contour detection |
| GPS accuracy | NEO-6M (±2.5m CEP) |
| Auto-upload interval | Every 30 seconds |

## 🏗️ Architecture
```
[Pi Camera] ──► [Raspberry Pi 4]
                      │
               MobileNet SSD (15fps)
                      │
            Pothole Detected?
                      │
               [GPS NEO-6M]
          lat/lon/speed/timestamp
                      │
              Save to SQLite
                      │
         Batch Upload (every 30s)
                      │
          [Flask Dashboard]
        City-Wide Leaflet Heatmap
```

## ⚙️ Hardware
| Component | Purpose |
|-----------|---------|
| Raspberry Pi 4 | Processing unit |
| Raspberry Pi Camera Module | Road video feed |
| GPS NEO-6M | Coordinate tagging |
| Power bank | Mobile power supply |
| Bicycle/vehicle mount | Any civic participant |

## 🚀 Quick Start
```bash
cd robotics-projects/3_pothole_detection
pip install -r requirements.txt
python src/main.py          # Start detector on Pi
python dashboard/app.py     # Start heatmap dashboard
# Open http://localhost:5000
```

## 📁 Structure
```
3_pothole_detection/
├── src/
│   ├── main.py         Main detection loop
│   ├── detector.py     MobileNet SSD + contour fallback
│   ├── gps_reader.py   GPS NEO-6M NMEA parser
│   ├── database.py     SQLite GPS-tagged records
│   ├── uploader.py     Background batch uploader
│   └── config.py       Configuration
├── dashboard/
│   └── app.py          Flask server + Leaflet.js heatmap
└── requirements.txt
```

## 🗺️ Dashboard Features
- Live interactive map (Leaflet.js + OpenStreetMap)
- Colour-coded markers: 🟢 Minor · 🟠 Moderate · 🔴 Severe
- Heatmap overlay for density visualisation
- Live stats counter (auto-refresh every 15s)
- `/api/export` endpoint for municipality data download
