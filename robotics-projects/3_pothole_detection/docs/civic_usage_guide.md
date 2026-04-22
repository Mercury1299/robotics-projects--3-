# Civic Usage Guide — Pothole Detection System

## For Individual Citizens (Bicycle Reporters)

### What You Need
- Raspberry Pi 4 in a small waterproof box
- Pi Camera Module (or USB camera)
- GPS NEO-6M module
- Power bank (10,000 mAh lasts ~6 hours)
- Bicycle handlebar mount or velcro strap

### How to Use
1. Power on the device before starting your ride
2. Wait 30 seconds for GPS to get a fix (LED on GPS module blinks)
3. Ride your normal route — detection is fully automatic
4. Device uploads data every 30 seconds when on WiFi
5. Data appears on the municipality dashboard in real time

### What Gets Reported
Every detected pothole automatically records:
- GPS coordinates (accurate to ±2.5 metres)
- Timestamp
- Severity (minor / moderate / severe)
- Photo evidence
- Your vehicle speed at time of detection

## For Municipality Officials

### Accessing the Dashboard
- Open http://[server-ip]:5000 in any browser
- No login required (open civic data)
- Map auto-refreshes every 15 seconds

### Exporting Data
```bash
# Download full dataset as JSON
curl http://[server-ip]:5000/api/export > potholes_export.json
```

### Prioritising Repairs
Use the heatmap density to identify high-priority areas:
- 🔴 **Red markers** = Severe damage (repair urgently)
- 🟠 **Orange markers** = Moderate (schedule within 2 weeks)
- 🟢 **Green markers** = Minor (routine maintenance)

Dense heatmap clusters = high-traffic damaged zones, prioritise first.
