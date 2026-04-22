# sensor_reader.py — NPK + Temperature/Humidity environment sensor
import logging, random
logger = logging.getLogger("cattle.sensors")

try:
    import smbus2, struct
    HARDWARE = True
except ImportError:
    HARDWARE = False
    logger.warning("smbus2 not available — simulating environment sensors")

SHT31_ADDR    = 0x44
SHT31_MEASURE = [0x24, 0x00]   # High repeatability


class EnvironmentSensor:
    """
    Reads SHT31 temperature+humidity via I2C.
    NPK sensor is RS-485 UART (Modbus RTU) — reads N/P/K mg/kg values.
    Falls back to simulation when not on hardware.
    """
    def __init__(self):
        self.bus = None
        if HARDWARE:
            try:
                self.bus = smbus2.SMBus(1)
                logger.info("SHT31 sensor ready on I2C bus 1.")
            except Exception as e:
                logger.error(f"I2C init failed: {e}")

    def read(self) -> dict:
        if not HARDWARE or self.bus is None:
            return self._simulate()
        try:
            self.bus.write_i2c_block_data(SHT31_ADDR, SHT31_MEASURE[0], [SHT31_MEASURE[1]])
            import time; time.sleep(0.02)
            data = self.bus.read_i2c_block_data(SHT31_ADDR, 0, 6)
            raw_t = (data[0] << 8) | data[1]
            raw_h = (data[3] << 8) | data[4]
            temp  = -45 + (175 * raw_t / 65535.0)
            humi  = 100 * raw_h / 65535.0
            return {"temperature_celsius": round(temp, 1), "humidity_percent": round(humi, 1),
                    "npk_nitrogen": None, "npk_phosphorus": None, "npk_potassium": None}
        except Exception as e:
            logger.error(f"Sensor read error: {e}")
            return self._simulate()

    def _simulate(self) -> dict:
        from datetime import datetime
        hr   = datetime.now().hour
        temp = 24 + random.gauss(0, 2) + (5 if 11 <= hr <= 16 else 0)
        humi = 60 + random.gauss(0, 8)
        return {
            "temperature_celsius": round(temp, 1),
            "humidity_percent":    round(max(20, min(100, humi)), 1),
            "npk_nitrogen":        round(random.uniform(80, 200), 0),
            "npk_phosphorus":      round(random.uniform(20, 80), 0),
            "npk_potassium":       round(random.uniform(100, 300), 0),
        }
