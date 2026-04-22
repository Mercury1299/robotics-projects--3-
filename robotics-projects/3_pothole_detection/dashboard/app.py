# app.py — Flask dashboard with Leaflet.js city-wide pothole heatmap
"""
Run: python dashboard/app.py
Open: http://localhost:5000
Features:
  - Live interactive map of all reported potholes (Leaflet.js)
  - Colour-coded markers: green=minor, orange=moderate, red=severe
  - Receives POST /upload from Raspberry Pi devices in the field
  - REST API for municipality data export
"""
from flask import Flask, request, jsonify, render_template_string
import sqlite3, sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from config   import DB_PATH
from database import get_conn, get_all_potholes, mark_uploaded

app = Flask(__name__)

MAP_HTML = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>Road Damage Heatmap — Mercury1299</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script src="https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js"></script>
  <style>
    * { margin:0; padding:0; box-sizing:border-box; }
    body { font-family: 'Segoe UI', sans-serif; background:#1a1a2e; color:#eee; }
    #header { padding:12px 20px; background:#16213e;
              border-bottom:2px solid #e94560; display:flex; align-items:center; gap:16px; }
    #header h1 { font-size:1.2rem; color:#e94560; }
    #header p  { font-size:0.8rem; color:#aaa; }
    #stats  { display:flex; gap:16px; margin-left:auto; }
    .stat   { background:#0f3460; padding:6px 14px; border-radius:8px; text-align:center; }
    .stat strong { display:block; font-size:1.3rem; color:#e94560; }
    .stat span   { font-size:0.7rem; color:#aaa; }
    #map { width:100vw; height: calc(100vh - 64px); }
    .legend { background:#16213e; padding:10px 14px; border-radius:8px;
              border:1px solid #333; line-height:1.8; font-size:0.8rem; }
    .dot { display:inline-block; width:12px; height:12px;
           border-radius:50%; margin-right:6px; vertical-align:middle; }
  </style>
</head>
<body>
<div id="header">
  <div>
    <h1>🚗 Road Damage Heatmap — Jalandhar</h1>
    <p>AI Pothole Detection | github.com/Mercury1299 | Bhuvan Puri</p>
  </div>
  <div id="stats">
    <div class="stat"><strong id="sTotal">–</strong><span>Total</span></div>
    <div class="stat"><strong id="sMinor">–</strong><span>Minor</span></div>
    <div class="stat"><strong id="sMod">–</strong><span>Moderate</span></div>
    <div class="stat"><strong id="sSevere">–</strong><span>Severe</span></div>
  </div>
</div>
<div id="map"></div>
<script>
const map = L.map('map').setView([31.3260, 75.5762], 13);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
  {attribution:'© OpenStreetMap contributors'}).addTo(map);

const colors = {minor:'#27ae60', moderate:'#e67e22', severe:'#e74c3c'};
const markers = L.layerGroup().addTo(map);
const heat    = L.heatLayer([], {radius:25, blur:15, maxZoom:17}).addTo(map);

const legend = L.control({position:'bottomright'});
legend.onAdd = () => {
  const d = L.DomUtil.create('div','legend');
  d.innerHTML = ['minor','moderate','severe'].map(s=>
    `<span class="dot" style="background:${colors[s]}"></span>${s.charAt(0).toUpperCase()+s.slice(1)}`
  ).join('<br/>');
  return d;
};
legend.addTo(map);

async function refresh(){
  const data = await fetch('/api/potholes').then(r=>r.json());
  markers.clearLayers();
  heat.setLatLngs([]);
  const heatPts = [];
  const counts  = {minor:0, moderate:0, severe:0};

  data.forEach(p => {
    counts[p.severity] = (counts[p.severity]||0) + 1;
    const wt = p.severity==='severe'?1.0 : p.severity==='moderate'?0.6 : 0.3;
    heatPts.push([p.latitude, p.longitude, wt]);

    const icon = L.circleMarker([p.latitude, p.longitude], {
      radius:8, fillColor: colors[p.severity]||'#888',
      color:'#fff', weight:1.5, fillOpacity:0.85
    });
    icon.bindPopup(`
      <b>${p.severity.toUpperCase()}</b><br/>
      Conf: ${(p.confidence*100).toFixed(0)}%<br/>
      Speed: ${p.speed_kmh} km/h<br/>
      GPS: ${p.latitude.toFixed(5)}, ${p.longitude.toFixed(5)}<br/>
      <small>${p.timestamp}</small>
    `);
    markers.addLayer(icon);
  });

  heat.setLatLngs(heatPts);
  document.getElementById('sTotal').textContent  = data.length;
  document.getElementById('sMinor').textContent  = counts.minor  || 0;
  document.getElementById('sMod').textContent    = counts.moderate|| 0;
  document.getElementById('sSevere').textContent = counts.severe || 0;
}

refresh();
setInterval(refresh, 15000);   // Auto-refresh every 15 seconds
</script>
</body>
</html>"""


@app.route("/")
def index():
    return render_template_string(MAP_HTML)


@app.route("/api/potholes")
def api_potholes():
    conn = get_conn(DB_PATH)
    rows = get_all_potholes(conn)
    conn.close()
    return jsonify(rows)


@app.route("/upload", methods=["POST"])
def upload():
    """Receive batch pothole records from Pi devices in the field."""
    data    = request.json
    records = data.get("potholes", [])
    conn    = get_conn(DB_PATH)
    saved   = 0
    for r in records:
        try:
            conn.execute("""
                INSERT OR IGNORE INTO potholes
                (timestamp, latitude, longitude, altitude, severity,
                 confidence, area_px, speed_kmh, satellites, photo_path, uploaded)
                VALUES (?,?,?,?,?,?,?,?,?,?,1)
            """, (r["timestamp"], r["latitude"], r["longitude"], r.get("altitude"),
                  r["severity"], r.get("confidence"), r.get("area_px"),
                  r.get("speed_kmh"), r.get("satellites"), r.get("photo_path","")))
            saved += 1
        except Exception as e:
            pass
    conn.commit(); conn.close()
    return jsonify({"saved": saved, "total": len(records)})


@app.route("/api/export")
def export():
    """Municipality data export endpoint."""
    conn  = get_conn(DB_PATH)
    rows  = get_all_potholes(conn)
    conn.close()
    return jsonify({
        "export_time": datetime.now().isoformat(),
        "total_potholes": len(rows),
        "by_severity": {
            "minor":    sum(1 for r in rows if r["severity"] == "minor"),
            "moderate": sum(1 for r in rows if r["severity"] == "moderate"),
            "severe":   sum(1 for r in rows if r["severity"] == "severe"),
        },
        "records": rows
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
