# database.py — SQLite setup and write helpers
import sqlite3, logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


def get_connection(db_path: str) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str):
    conn = get_connection(db_path)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            zone_id          INTEGER NOT NULL,
            timestamp        TEXT    NOT NULL,
            moisture_percent REAL    NOT NULL,
            temperature_c    REAL    NOT NULL,
            is_simulated     INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS irrigation_events (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            zone_id          INTEGER NOT NULL,
            timestamp        TEXT    NOT NULL,
            duration_seconds INTEGER NOT NULL,
            litres_used      REAL,
            triggered_by     TEXT DEFAULT 'auto'
        );
        CREATE TABLE IF NOT EXISTS weather_skips (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   TEXT NOT NULL,
            rain_mm     REAL,
            description TEXT
        );
    """)
    conn.commit()
    conn.close()
    logger.info(f"Database ready: {db_path}")


def log_sensor(conn, zone_id, moisture, temperature, simulated=False):
    conn.execute(
        "INSERT INTO sensor_readings (zone_id, timestamp, moisture_percent, temperature_c, is_simulated) VALUES (?,?,?,?,?)",
        (zone_id, datetime.now().isoformat(), moisture, temperature, int(simulated))
    )
    conn.commit()


def log_irrigation(conn, zone_id, duration_seconds, litres, triggered_by="auto"):
    conn.execute(
        "INSERT INTO irrigation_events (zone_id, timestamp, duration_seconds, litres_used, triggered_by) VALUES (?,?,?,?,?)",
        (zone_id, datetime.now().isoformat(), duration_seconds, litres, triggered_by)
    )
    conn.commit()


def log_weather_skip(conn, rain_mm, description):
    conn.execute(
        "INSERT INTO weather_skips (timestamp, rain_mm, description) VALUES (?,?,?)",
        (datetime.now().isoformat(), rain_mm, description)
    )
    conn.commit()
