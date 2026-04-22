# Admin Guide — Smart Parking System

## Daily Operations

### Checking Revenue
Revenue is visible in real time on Blynk app (Virtual Pin V12).
The LCD also shows total revenue on line 4 after each transaction.

### Adding New RFID Cards
No programming needed — any new card is automatically accepted
as a new user on first scan (entry). The system assigns it the
next available slot.

To restrict to registered cards only, uncomment the whitelist
section in `smart_parking.ino` and add authorised UIDs:
```cpp
// Uncomment to enable whitelist:
// String authorisedCards[] = {"A1B2C3D4", "E5F6A7B8"};
```

### Resetting Revenue Counter
To reset daily revenue, power-cycle the ESP32.
For persistent revenue tracking across reboots, use EEPROM:
```cpp
#include <EEPROM.h>
EEPROM.begin(512);
EEPROM.put(0, totalRevenue);
EEPROM.commit();
```

### Checking Blynk Dashboard
1. Open Blynk app on phone
2. Select your project
3. All 28 virtual pins update every 5 seconds

## Troubleshooting

| Problem | Cause | Fix |
|---------|-------|-----|
| Gate not opening | Servo disconnected | Check GPIO 18/19 wiring |
| RFID not reading | Antenna distance | Hold card within 3cm |
| Wrong slot shown occupied | IR sensor dirty | Clean IR lens with cloth |
| Blynk offline | WiFi issue | Check SSID/password in code |
| LCD blank | I2C address wrong | Try `0x3F` instead of `0x27` |

## Hardware Maintenance
- Clean IR sensor lenses monthly (dust causes false triggers)
- Check servo gear teeth for wear every 3 months
- Ensure relay module is rated for your solenoid/barrier voltage
