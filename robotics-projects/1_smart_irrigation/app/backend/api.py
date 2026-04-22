# api.py — FastAPI backend consumed by Flutter mobile app
"""
Endpoints:
  GET  /              status
  GET  /zones         live sensor readings for all 4 zones
  GET  /weather       current OpenWeatherMap forecast
  POST /valve/{id}    manual valve open/close command
  GET  /history/{id}  moisture chart data (7 days)
  GET  /report        download weekly PDF
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3, sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from config import ZONE_CONFIG, MOISTURE_THRESHOLDS, OPENWEATHER_API_KEY, CITY_NAME, COUNTRY_CODE, DB_PATH
from weather_api import WeatherService

app = FastAPI(title="Smart Irrigation API", version="1.0.0",
              description="github.com/Mercury1299 — Bhuvan Puri")

weather_svc = WeatherService(OPENWEATHER_API_KEY, CITY_NAME, COUNTRY_CODE)


class ValveCmd(BaseModel):
    action: str            # "open" | "close"
    duration_seconds: int = 60


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.get("/")
def root():
    return {"system": "Smart Irrigation", "zones": len(ZONE_CONFIG), "status": "running",
            "author": "Bhuvan Puri", "github": "https://github.com/Mercury1299"}


@app.get("/zones")
def get_zones():
    conn = db()
    result = []
    for zid, cfg in ZONE_CONFIG.items():
        row = conn.execute(
            "SELECT moisture_percent, temperature_c, timestamp FROM sensor_readings "
            "WHERE zone_id=? ORDER BY timestamp DESC LIMIT 1", (zid,)
        ).fetchone()
        mois, temp, ts = (row["moisture_percent"], row["temperature_c"], row["timestamp"]) if row else (50.0, 25.0, "–")
        last_irr = conn.execute(
            "SELECT timestamp FROM irrigation_events WHERE zone_id=? ORDER BY timestamp DESC LIMIT 1", (zid,)
        ).fetchone()
        thr = MOISTURE_THRESHOLDS[cfg["crop"]]
        result.append({
            "zone_id": zid, "name": cfg["name"], "crop": cfg["crop"],
            "moisture_percent": mois, "temperature_celsius": temp,
            "last_reading": ts, "last_irrigated": last_irr["timestamp"] if last_irr else "Never",
            "needs_water": mois < thr["min"],
            "moisture_target": f"{thr['min']}–{thr['max']}%",
        })
    conn.close()
    return result


@app.get("/weather")
def get_weather():
    f = weather_svc.get_forecast()
    if not f:
        raise HTTPException(503, "Weather service unavailable")
    return {
        "description": f.description, "temperature_c": f.temperature_celsius,
        "humidity_pct": f.humidity_percent, "rain_24h_mm": f.rain_amount_mm,
        "rain_expected": f.rain_expected_24h,
        "recommendation": "⛔ Skip – rain coming" if f.rain_expected_24h else "✅ OK to irrigate",
    }


@app.post("/valve/{zone_id}")
def control_valve(zone_id: int, cmd: ValveCmd):
    if zone_id not in ZONE_CONFIG:
        raise HTTPException(404, f"Zone {zone_id} not found")
    if cmd.action not in ("open", "close"):
        raise HTTPException(400, "action must be open or close")
    return {"zone_id": zone_id, "action": cmd.action,
            "duration_seconds": cmd.duration_seconds,
            "timestamp": datetime.now().isoformat(), "status": "command queued"}


@app.get("/history/{zone_id}")
def get_history(zone_id: int, days: int = 7):
    if zone_id not in ZONE_CONFIG:
        raise HTTPException(404, f"Zone {zone_id} not found")
    conn  = db()
    since = (datetime.now() - timedelta(days=days)).isoformat()
    rows  = conn.execute(
        "SELECT timestamp, moisture_percent, temperature_c FROM sensor_readings "
        "WHERE zone_id=? AND timestamp > ? ORDER BY timestamp", (zone_id, since)
    ).fetchall()
    conn.close()
    return {"zone_id": zone_id, "zone_name": ZONE_CONFIG[zone_id]["name"], "days": days,
            "readings": [{"timestamp": r[0], "moisture": r[1], "temperature": r[2]} for r in rows]}


@app.get("/report")
def download_report():
    path = Path("reports/output/weekly_report.pdf")
    if not path.exists():
        raise HTTPException(404, "Report not yet generated. Run reports/pdf_generator.py")
    return FileResponse(path, media_type="application/pdf", filename="irrigation_weekly_report.pdf")
