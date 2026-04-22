# Hardware Wiring Guide — Smart Parking System

## ESP32 Pin Connections

### RFID MFRC522
| MFRC522 | ESP32 |
|---------|-------|
| SDA (SS) | GPIO 5 |
| SCK | GPIO 18 (SPI CLK) |
| MOSI | GPIO 23 |
| MISO | GPIO 19 |
| RST | GPIO 22 |
| GND | GND |
| 3.3V | 3.3V |

### Servo Motors
| Servo | ESP32 GPIO |
|-------|-----------|
| Entry Gate Servo (signal) | GPIO 18 |
| Exit Gate Servo (signal) | GPIO 19 |
| Both servo VCC | 5V (external supply) |
| Both servo GND | GND |

> ⚠️ Power servos from external 5V supply, not ESP32 3.3V

### IR Proximity Sensors (3 per slot)
| Sensor | ESP32 GPIO |
|--------|-----------|
| Slot 1 – IR1 | GPIO 34 |
| Slot 1 – IR2 | GPIO 35 |
| Slot 1 – IR3 | GPIO 32 |
| Slot 2 – IR1 | GPIO 33 |
| Slot 2 – IR2 | GPIO 25 |
| Slot 2 – IR3 | GPIO 26 |
| Slot 3 – IR1 | GPIO 27 |
| Slot 3 – IR2 | GPIO 14 |
| Slot 3 – IR3 | GPIO 12 |

### LED Indicators (per slot: 1 Red + 1 Green)
| LED | ESP32 GPIO | Meaning |
|-----|-----------|---------|
| Slot 1 RED | GPIO 2 | Occupied |
| Slot 1 GRN | GPIO 15 | Available |
| Slot 2 RED | GPIO 0 | Occupied |
| Slot 2 GRN | GPIO 16 | Available |
| Slot 3 RED | GPIO 17 | Occupied |
| Slot 3 GRN | GPIO 21 | Available |

> Use 220Ω current-limiting resistors for all LEDs

### 20×4 I2C LCD
| LCD | ESP32 |
|-----|-------|
| SDA | GPIO 21 (I2C SDA) |
| SCL | GPIO 22 (I2C SCL) |
| VCC | 5V |
| GND | GND |

### Buzzer
| Buzzer | ESP32 |
|--------|-------|
| + | GPIO 4 (via NPN transistor) |
| – | GND |

## Libraries Required (Arduino IDE)
- Blynk (by Volodymyr Shymanskyy)
- MFRC522 (by GithubCommunity)
- ESP32Servo (by Kevin Harrington)
- LiquidCrystal_I2C (by Frank de Brabander)
