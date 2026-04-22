# 🅿️ IoT Smart Parking Management System v12.2

> Fully automated campus parking with RFID, dynamic billing, and 28-pin Blynk cloud dashboard. **60% less vehicle search time.**

![C++](https://img.shields.io/badge/C%2B%2B-00599C?style=flat&logo=c%2B%2B&logoColor=white)
![Arduino](https://img.shields.io/badge/Arduino-00979D?style=flat&logo=Arduino&logoColor=white)
![ESP32](https://img.shields.io/badge/ESP32-E7352C?style=flat)
![Blynk](https://img.shields.io/badge/Blynk-00C853?style=flat)

## 📊 Results
| Metric | Value |
|--------|-------|
| Vehicle search time reduction | **60%** |
| Max concurrent users | 10 |
| Billing interval | Rs.20 / 20 seconds |
| Blynk virtual pins | **28** |
| Offline resilience | ✅ Full (gates + billing) |
| RFID auto-recovery | After 3 errors |

## 🏗️ Architecture
```
[RFID Card Scan]
      │
   Entry or Exit?
   ┌─────────────┐
   │ Entry       │ Exit
   ▼             ▼
Assign Slot   Calculate Fee
Open Entry    Open Exit
Gate (4s)     Gate (4s)
   │             │
   └──── Log ────┘
         │
    [Blynk Cloud]   [LCD Display]
    28 virtual pins  Live status
         │
    Farmer's Phone
    (Dashboard App)
```

## ⚙️ Hardware BOM
| Component | Qty | Purpose |
|-----------|-----|---------|
| ESP32 Dev Board | 1 | WiFi microcontroller |
| MFRC522 RFID Module | 1 | Card reader |
| RFID Cards/Tags | 10+ | One per user |
| IR Proximity Sensor | 9 | 3 per parking slot |
| SG90 Servo Motor | 2 | Entry + exit gate |
| 20×4 I2C LCD | 1 | On-site display |
| Active Buzzer | 1 | Audio feedback |
| Red LED + Green LED | 3 each | Slot indicators |
| 220Ω Resistors | 6 | LED current limiting |
| 5V 2A Power Supply | 1 | Servo power |

## 🚀 Quick Start
1. Install Arduino IDE and ESP32 board support
2. Install libraries: Blynk, MFRC522, ESP32Servo, LiquidCrystal_I2C
3. Open `src/smart_parking.ino`
4. Fill in WiFi SSID/password and Blynk auth token
5. Wire hardware per `src/wiring_diagram.md`
6. Upload to ESP32
7. Open Blynk app → configure pins per `src/blynk_dashboard_pins.md`

## 📁 Structure
```
4_smart_parking/
├── src/
│   ├── smart_parking.ino      Full ESP32 firmware (C++ Arduino)
│   ├── blynk_dashboard_pins.md  28-pin Blynk configuration guide
│   └── wiring_diagram.md      Full hardware wiring reference
└── README.md
```

## 💳 Billing Engine
- Rs. **20 per 20-second interval**
- Minimum charge: Rs. **20** (even for <20 seconds)
- Formula: `fee = max(20, floor(duration_ms / 20000) * 20)`
- Revenue tracked cumulatively on Blynk V12

## 🌐 Offline Mode
ESP32 continues full operation without internet:
- IR sensors update LED indicators
- RFID grants entry/exit
- Billing calculated in SRAM
- Blynk syncs automatically when WiFi returns
