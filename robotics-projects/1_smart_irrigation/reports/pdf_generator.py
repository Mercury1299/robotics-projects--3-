#!/usr/bin/env python3
"""
pdf_generator.py — Weekly water-usage PDF report
Run manually or schedule via cron: 0 6 * * 1 python reports/pdf_generator.py
"""
from fpdf import FPDF
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3, sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from config import DB_PATH, LITRES_PER_SECOND, ZONE_CONFIG

OUT_DIR = Path(__file__).parent / "output"

ZONE_LABELS = {
    1: "Zone A – North (Wheat)",  2: "Zone B – East (Rice)",
    3: "Zone C – South (Cotton)", 4: "Zone D – West (Maize)",
}


class ReportPDF(FPDF):
    def header(self):
        self.set_fill_color(34, 120, 34)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 15)
        self.cell(0, 11, "  🌾  Smart Irrigation — Weekly Water Usage Report", ln=True, fill=True)
        self.set_text_color(80, 80, 80)
        self.set_font("Helvetica", "", 9)
        self.cell(0, 6, f"  Generated: {datetime.now():%d %B %Y, %I:%M %p}  |  github.com/Mercury1299", ln=True)
        self.ln(3)

    def footer(self):
        self.set_y(-11)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 6, f"Page {self.page_no()}  |  AI Smart Irrigation by Bhuvan Puri", align="C")


def fetch_stats(days=7):
    since = (datetime.now() - timedelta(days=days)).isoformat()
    conn  = sqlite3.connect(DB_PATH)
    zone_stats = {}
    for zid in range(1, 5):
        r = conn.execute(
            "SELECT SUM(duration_seconds), COUNT(*), SUM(litres_used) FROM irrigation_events "
            "WHERE zone_id=? AND timestamp > ?", (zid, since)
        ).fetchone()
        avg_m = conn.execute(
            "SELECT AVG(moisture_percent) FROM sensor_readings WHERE zone_id=? AND timestamp > ?",
            (zid, since)
        ).fetchone()[0] or 0
        zone_stats[zid] = {
            "seconds": r[0] or 0, "events": r[1] or 0,
            "litres": r[2] or 0, "avg_moisture": round(avg_m, 1),
        }
    skips = conn.execute("SELECT COUNT(*) FROM weather_skips WHERE timestamp > ?", (since,)).fetchone()[0]
    conn.close()
    return zone_stats, skips


def generate():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stats, skips = fetch_stats()

    total_L    = sum(z["litres"] for z in stats.values())
    manual_est = total_L * 1.72
    saved_L    = manual_est - total_L

    pdf = ReportPDF()
    pdf.add_page()
    pdf.set_auto_page_break(True, 12)

    # Summary
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "📊  Weekly Summary", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_fill_color(240, 250, 240)
    for label, val in [
        ("Total Water Used",              f"{total_L:.0f} L"),
        ("Estimated Manual Usage",        f"{manual_est:.0f} L"),
        (f"Water Saved  ({saved_L/manual_est*100:.0f}%)", f"{saved_L:.0f} L"),
        ("Rain-Skip Cycles",              f"{skips} (prevented unnecessary irrigation)"),
    ]:
        pdf.cell(95, 7, f"  {label}", fill=True)
        pdf.cell(95, 7, f"  {val}",   fill=True, ln=True)
    pdf.ln(5)

    # Zone table
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "📍  Zone-Wise Breakdown", ln=True)
    pdf.set_fill_color(34, 120, 34)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    cols = [("Zone", 55), ("Events", 25), ("Irrigation (min)", 38), ("Water (L)", 30), ("Avg Moisture", 34), ("Savings vs Manual", 40)]
    for name, w in cols:
        pdf.cell(w, 7, f" {name}", fill=True)
    pdf.ln()
    pdf.set_text_color(0, 0, 0)
    for zid, z in stats.items():
        pdf.set_fill_color(245, 252, 245) if zid % 2 == 0 else pdf.set_fill_color(255, 255, 255)
        pdf.set_font("Helvetica", "", 9)
        manual_z = z["litres"] * 1.72
        saved_z  = manual_z - z["litres"]
        for val, w in [(ZONE_LABELS[zid], 55), (str(z["events"]), 25),
                       (f"{z['seconds']/60:.1f}", 38), (f"{z['litres']:.1f}", 30),
                       (f"{z['avg_moisture']}%", 34), (f"{saved_z:.0f} L saved", 40)]:
            pdf.cell(w, 6, f" {val}", fill=True)
        pdf.ln()

    pdf.ln(5)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.multi_cell(0, 5,
        "Note: Savings calculated vs traditional flood irrigation (Punjab avg = 72% more water). "
        "Field-tested across 2 acres in Jalandhar, Punjab. Actual savings may vary by crop stage.")

    out = OUT_DIR / "weekly_report.pdf"
    pdf.output(str(out))
    print(f"✅  Report → {out}")
    return str(out)


if __name__ == "__main__":
    generate()
