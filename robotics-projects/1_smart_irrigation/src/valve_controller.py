# valve_controller.py — GPIO relay control for solenoid irrigation valves
import time, logging
logger = logging.getLogger(__name__)

try:
    import RPi.GPIO as GPIO
    HARDWARE_AVAILABLE = True
except ImportError:
    HARDWARE_AVAILABLE = False
    logger.warning("RPi.GPIO not found — valve actions simulated.")


class ValveController:
    """
    Controls a 4-channel active-LOW relay module.
    GPIO LOW  = relay energised = solenoid valve OPEN  (water flows)
    GPIO HIGH = relay off       = solenoid valve CLOSED (no flow)
    Always call cleanup() on program exit to close all valves safely.
    """
    def __init__(self, zone_config: dict):
        self.zone_config = zone_config
        self.open_valves: set = set()
        if HARDWARE_AVAILABLE:
            GPIO.setmode(GPIO.BCM)
            GPIO.setwarnings(False)
            for z, cfg in zone_config.items():
                GPIO.setup(cfg["relay_pin"], GPIO.OUT, initial=GPIO.HIGH)
                logger.info(f"Zone {z} relay GPIO{cfg['relay_pin']} initialised (closed).")

    def open_valve(self, zone_id: int):
        pin = self.zone_config[zone_id]["relay_pin"]
        self.open_valves.add(zone_id)
        if HARDWARE_AVAILABLE:
            GPIO.output(pin, GPIO.LOW)
        logger.info(f"✅ OPEN  valve — Zone {zone_id} (GPIO{pin})")

    def close_valve(self, zone_id: int):
        pin = self.zone_config[zone_id]["relay_pin"]
        self.open_valves.discard(zone_id)
        if HARDWARE_AVAILABLE:
            GPIO.output(pin, GPIO.HIGH)
        logger.info(f"🔒 CLOSE valve — Zone {zone_id} (GPIO{pin})")

    def irrigate_zone(self, zone_id: int, duration_seconds: int):
        name = self.zone_config[zone_id]["name"]
        logger.info(f"💧 Irrigating {name} for {duration_seconds}s")
        self.open_valve(zone_id)
        time.sleep(duration_seconds)
        self.close_valve(zone_id)

    def emergency_close_all(self):
        logger.warning("⚠️ Emergency: closing all valves.")
        for z in list(self.open_valves):
            self.close_valve(z)

    def cleanup(self):
        self.emergency_close_all()
        if HARDWARE_AVAILABLE:
            GPIO.cleanup()
        logger.info("GPIO cleanup done.")
