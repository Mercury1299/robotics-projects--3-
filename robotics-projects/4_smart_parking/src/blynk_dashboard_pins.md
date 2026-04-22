# Blynk Cloud Dashboard — Virtual Pin Map (28 Pins)

| Virtual Pin | Label | Type | Description |
|-------------|-------|------|-------------|
| V0 | Slot 1 Status | String | "Available" / "Occupied" |
| V1 | Slot 2 Status | String | "Available" / "Occupied" |
| V2 | Slot 3 Status | String | "Available" / "Occupied" |
| V10 | Total Entries | Integer | Cumulative entry count |
| V11 | Total Exits | Integer | Cumulative exit count |
| V12 | Total Revenue | Float | Rs. total earned today |
| V13 | Free Slots | Integer | Available slots right now |
| V20 | Session 1 Info | String | "Slot X – UID..." |
| V21 | Session 1 Fee | String | "Rs.40 (80s)" |
| V22 | Session 2 Info | String | |
| V23 | Session 2 Fee | String | |
| V24 | Session 3 Info | String | |
| V25 | Session 3 Fee | String | |
| V26 | Session 4 Info | String | |
| V27 | Session 4 Fee | String | |
| V28 | Active Users | Integer | Currently parked count |

## Blynk Widgets Recommended
- **V0–V2**: Value Display widgets (colour: green=available, red=occupied)
- **V10–V13**: Value Display widgets
- **V12**: Gauge widget (Rs. revenue meter)
- **V20–V27**: Value Display (small, 2-column layout)
- **V28**: LED widget (lit when parking full)

## Offline Mode
When WiFi is lost, the ESP32 continues:
- Reading IR sensors and updating LEDs
- Opening/closing servo gates on RFID scan
- Running billing calculations in memory
- Blynk updates resume automatically when WiFi reconnects
