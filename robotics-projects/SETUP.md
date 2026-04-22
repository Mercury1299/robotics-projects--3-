# 🚀 How to Upload This to GitHub (Mercury1299)

## Step 1 — Create the GitHub Repository

1. Go to https://github.com/new
2. Repository name: **robotics-projects**
3. Description: `AI & IoT projects — Smart Irrigation, Cattle Health, Pothole Detection, Smart Parking`
4. Set to **Public**
5. ❌ Do NOT initialise with README (we have our own)
6. Click **Create repository**

## Step 2 — Upload Files

### Option A: GitHub Web Upload (Easiest)
1. Download the `robotics-projects.zip` file from Claude
2. Unzip it on your computer
3. On GitHub, click **uploading an existing file**
4. Drag and drop all folders and files
5. Commit message: `🚀 Initial commit — All 4 robotics projects`
6. Click **Commit changes**

### Option B: Git Command Line
```bash
# Unzip the downloaded folder
cd robotics-projects

git init
git add .
git commit -m "🚀 Initial commit — All 4 robotics projects"
git branch -M main
git remote add origin https://github.com/Mercury1299/robotics-projects.git
git push -u origin main
```

## Step 3 — After Upload

### Add your LinkedIn URL
Edit `README.md` and replace the LinkedIn badge URL with your actual profile.

### Run the ML model locally (Project 1)
```bash
cd 1_smart_irrigation
pip install -r requirements.txt
python ml/train_model.py
```

### Test pothole detection (Project 3)
```bash
cd 3_pothole_detection
pip install -r requirements.txt
python src/main.py       # Uses webcam + simulated GPS
python dashboard/app.py  # http://localhost:5000
```

### Flash Smart Parking (Project 4)
1. Open `4_smart_parking/src/smart_parking.ino` in Arduino IDE
2. Add your WiFi + Blynk credentials
3. Select Board: ESP32 Dev Module
4. Upload

## Step 4 — Enable GitHub Actions CI
Once pushed, go to your repo → **Actions** tab → CI runs automatically on every push.

---
*Built by Bhuvan Puri | github.com/Mercury1299*
