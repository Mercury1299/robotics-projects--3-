# sensor_reader.py — Soil moisture + temperature sensor reader
import time, logging
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional

logger = logging.getLogger(__name__)

try:
    import board, busio
    import adafruit_ads1x15.ads1115 as ADS
    from adafruit_ads1x15.analog_in import AnalogIn
    import w1thermsensor
    HARDWARE_AVAILABLE = True
except (ImportError, NotImplementedError):
    HARDWARE_AVAILABLE = False
    logger.warning("RPi hardware not found — running in SIMULATION mode")


@dataclass
class SensorReading:
    zone_id: int
    timestamp: datetime
    moisture_percent: float
    temperature_celsius: float
    is_simulated: bool = False

    def needs_irrigation(self, thresholds: dict) -> bool:
        return self.moisture_percent < thresholds["min"]


class SensorReader:
    """
    Reads 4 capacitive soil moisture sensors via ADS1115 ADC (I2C)
    and DS18B20 temperature sensors via 1-Wire (GPIO).
    Falls back to realistic simulation when not on Raspberry Pi hardware.
    """
    def __init__(self, zone_config: dict):
        self.zone_config = zone_config
        self.adc = None
        self.temp_sensors = {}
        self._init_hardware()

    def _init_hardware(self):
        if not HARDWARE_AVAILABLE:
            return
        try:
            i2c = busio.I2C(board.SCL, board.SDA)
            self.adc = ADS.ADS1115(i2c)
            logger.info("ADS1115 ADC ready on I2C.")
        except Exception as e:
            logger.error(f"ADC init failed: {e}")
        try:
            sensors = w1thermsensor.W1ThermSensor.get_available_sensors()
            for i, s in enumerate(sensors):
                self.temp_sensors[i + 1] = s
            logger.info(f"{len(sensors)} DS18B20 sensors found.")
        except Exception as e:
            logger.error(f"Temp sensor init failed: {e}")

    def read_zone(self, zone_id: int) -> Optional[SensorReading]:
        if not HARDWARE_AVAILABLE or self.adc is None:
            return self._simulate(zone_id)
        try:
            ch   = AnalogIn(self.adc, self.zone_config[zone_id]["moisture_adc_ch"])
            raw  = ch.value                                  # 0–26400
            pct  = max(0.0, min(100.0, (26400 - raw) / 134.0))
            temp = self.temp_sensors[zone_id].get_temperature() if zone_id in self.temp_sensors else 25.0
            return SensorReading(zone_id, datetime.now(), round(pct, 1), round(temp, 1))
        except Exception as e:
            logger.error(f"Zone {zone_id} read error: {e}")
            return None

    def read_all_zones(self) -> Dict[int, SensorReading]:
        readings = {}
        for z in self.zone_config:
            r = self.read_zone(z)
            if r:
                readings[z] = r
                logger.info(f"Zone {z}: {r.moisture_percent}% moisture, {r.temperature_celsius}°C")
        return readings

    def _simulate(self, zone_id: int) -> SensorReading:
        import random
        hour     = datetime.now().hour
        moisture = max(20, min(90, 55 - (hour - 6) * 1.2 + random.gauss(0, 5)))
        temp     = 22 + random.gauss(0, 3) + (3 if 10 <= hour <= 16 else 0)
        return SensorReading(zone_id, datetime.now(), round(moisture, 1), round(temp, 1), is_simulated=True)
