# database.py — SQLite storage for GPS-tagged pothole records
import sqlite3, logging
from datetime import datetime
from pathlib import Path
logger = logging.getLogger("pothole.db")


def get_conn(db_path: str) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str):
    conn = get_conn(db_path)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS potholes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   TEXT    NOT NULL,
            latitude    REAL    NOT NULL,
            longitude   REAL    NOT NULL,
            altitude    REAL,
            severity    TEXT    NOT NULL,
            confidence  REAL,
            area_px     INTEGER,
            speed_kmh   REAL,
            satellites  INTEGER,
            photo_path  TEXT,
            uploaded    INTEGER DEFAULT 0
        );
    """)
    conn.commit()
    conn.close()
    logger.info(f"Pothole database ready: {db_path}")


def save_pothole(conn, lat, lon, alt, severity, confidence, area_px,
                 speed_kmh, satellites, photo_path=""):
    conn.execute("""
        INSERT INTO potholes
        (timestamp, latitude, longitude, altitude, severity, confidence,
         area_px, speed_kmh, satellites, photo_path)
        VALUES (?,?,?,?,?,?,?,?,?,?)
    """, (datetime.now().isoformat(), lat, lon, alt, severity,
          confidence, area_px, speed_kmh, satellites, photo_path))
    conn.commit()


def get_all_potholes(conn) -> list:
    return [dict(r) for r in conn.execute(
        "SELECT * FROM potholes ORDER BY timestamp DESC"
    ).fetchall()]


def get_unuploaded(conn) -> list:
    return [dict(r) for r in conn.execute(
        "SELECT * FROM potholes WHERE uploaded=0"
    ).fetchall()]


def mark_uploaded(conn, pothole_ids: list):
    conn.execute(
        f"UPDATE potholes SET uploaded=1 WHERE id IN ({','.join('?' * len(pothole_ids))})",
        pothole_ids
    )
    conn.commit()
