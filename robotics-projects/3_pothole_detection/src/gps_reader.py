# gps_reader.py — GPS NEO-6M NMEA reader via UART
import logging
from dataclasses import dataclass
from typing import Optional
logger = logging.getLogger("pothole.gps")

try:
    import serial
    import pynmea2
    HARDWARE = True
except ImportError:
    HARDWARE = False
    logger.warning("serial/pynmea2 not installed — GPS simulated")


@dataclass
class GPSFix:
    latitude:  float
    longitude: float
    altitude:  float
    speed_kmh: float
    satellites: int
    timestamp: str


class GPSReader:
    """
    Reads NMEA sentences from GPS NEO-6M via UART (/dev/ttyUSB0 on Pi).
    Parses GGA (position + altitude) and RMC (speed + time) sentences.
    Falls back to Jalandhar coordinates for development/testing.
    """
    def __init__(self, port: str = "/dev/ttyUSB0", baud: int = 9600, timeout: float = 2.0):
        self.ser = None
        if HARDWARE:
            try:
                self.ser = serial.Serial(port, baud, timeout=timeout)
                logger.info(f"GPS NEO-6M connected on {port}@{baud}baud")
            except Exception as e:
                logger.error(f"GPS init failed: {e}")

    def get_fix(self) -> Optional[GPSFix]:
        if not HARDWARE or self.ser is None:
            return self._simulate()
        lat = lon = alt = speed = 0.0
        sats = 0
        ts   = ""
        try:
            for _ in range(20):     # read up to 20 sentences to get a fix
                raw = self.ser.readline().decode("ascii", errors="replace").strip()
                if not raw.startswith("$"):
                    continue
                try:
                    msg = pynmea2.parse(raw)
                    if isinstance(msg, pynmea2.GGA) and msg.latitude:
                        lat  = msg.latitude
                        lon  = msg.longitude
                        alt  = float(msg.altitude or 0)
                        sats = int(msg.num_sats or 0)
                        ts   = str(msg.timestamp)
                    elif isinstance(msg, pynmea2.RMC) and msg.spd_over_grnd is not None:
                        speed = float(msg.spd_over_grnd) * 1.852    # knots → km/h
                except pynmea2.ParseError:
                    continue
            if lat and lon:
                return GPSFix(lat, lon, alt, round(speed, 1), sats, ts)
        except Exception as e:
            logger.error(f"GPS read error: {e}")
        return None

    def _simulate(self) -> GPSFix:
        import random
        from datetime import datetime
        # Simulate movement around Jalandhar
        lat = 31.3260 + random.gauss(0, 0.001)
        lon = 75.5762 + random.gauss(0, 0.001)
        return GPSFix(
            latitude   = round(lat, 6),
            longitude  = round(lon, 6),
            altitude   = 234.0,
            speed_kmh  = round(random.uniform(10, 25), 1),
            satellites = random.randint(6, 12),
            timestamp  = datetime.now().strftime("%H:%M:%S"),
        )

    def close(self):
        if self.ser:
            self.ser.close()
