#!/usr/bin/env python3
"""
main.py — AI-Powered Smart Irrigation Controller
Author : Bhuvan Puri | GitHub: github.com/Mercury1299
Hardware: Raspberry Pi 4, ADS1115 ADC, DS18B20, 4-ch Relay, Solenoid Valves

Loop (every 15 min):
  1. Check 24-h weather forecast  → skip if rain expected
  2. Read all 4 zone soil sensors
  3. For each dry zone → ML model predicts optimal watering duration
  4. Open solenoid valve for predicted time, then close
  5. Log everything to SQLite; serve via FastAPI for Flutter app
"""
import time, logging, signal, sys
from datetime import datetime
from pathlib import Path

from config import (ZONE_CONFIG, MOISTURE_THRESHOLDS, SENSOR_READ_INTERVAL_MINUTES,
                    OPENWEATHER_API_KEY, CITY_NAME, COUNTRY_CODE, DB_PATH, LITRES_PER_SECOND)
from sensor_reader   import SensorReader
from weather_api     import WeatherService
from valve_controller import ValveController
from database        import init_db, get_connection, log_sensor, log_irrigation, log_weather_skip
sys.path.append(str(Path(__file__).parent.parent / "ml"))
from predict import IrrigationPredictor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("logs/irrigation.log")],
)
logger = logging.getLogger("irrigation.main")


def main():
    Path("logs").mkdir(exist_ok=True)
    init_db(DB_PATH)

    sensors   = SensorReader(ZONE_CONFIG)
    weather   = WeatherService(OPENWEATHER_API_KEY, CITY_NAME, COUNTRY_CODE)
    valves    = ValveController(ZONE_CONFIG)
    predictor = IrrigationPredictor()
    conn      = get_connection(DB_PATH)

    def shutdown(sig, frame):
        logger.info("Shutdown — closing all valves.")
        valves.cleanup()
        conn.close()
        sys.exit(0)

    signal.signal(signal.SIGINT,  shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    logger.info("🌾 Smart Irrigation Controller started.")
    cycle = 0

    while True:
        cycle += 1
        logger.info(f"\n── Cycle #{cycle}  {datetime.now():%Y-%m-%d %H:%M:%S} ──")

        # Step 1: Weather check
        skip = weather.should_skip_irrigation()
        if skip:
            logger.info("🌧️  Rain predicted — skipping irrigation.")
            # Log the skip
            forecast = weather.get_forecast()
            if forecast:
                log_weather_skip(conn, forecast.rain_amount_mm, forecast.description)

        # Step 2: Read sensors
        readings = sensors.read_all_zones()

        for zone_id, reading in readings.items():
            crop       = ZONE_CONFIG[zone_id]["crop"]
            thresholds = MOISTURE_THRESHOLDS[crop]
            name       = ZONE_CONFIG[zone_id]["name"]
            log_sensor(conn, zone_id, reading.moisture_percent,
                       reading.temperature_celsius, reading.is_simulated)

            logger.info(f"  {name}: {reading.moisture_percent}% moisture "
                        f"(need {thresholds['min']}–{thresholds['max']}%), {reading.temperature_celsius}°C")

            if skip:
                continue

            if reading.needs_irrigation(thresholds):
                duration = predictor.predict_duration(
                    crop=crop,
                    current_moisture=reading.moisture_percent,
                    temperature=reading.temperature_celsius,
                    target_moisture=thresholds["max"],
                )
                litres = round(duration * LITRES_PER_SECOND, 2)
                logger.info(f"  💧 Irrigating Zone {zone_id} for {duration}s (~{litres}L)")
                valves.irrigate_zone(zone_id, duration)
                log_irrigation(conn, zone_id, duration, litres)
            else:
                logger.info(f"  ✅ Zone {zone_id} moisture OK.")

        time.sleep(SENSOR_READ_INTERVAL_MINUTES * 60)


if __name__ == "__main__":
    main()
