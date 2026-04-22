#!/usr/bin/env python3
"""
main.py — AI Pothole Detection & Road Damage Reporting System
Author : Bhuvan Puri | GitHub: github.com/Mercury1299
Hardware: Raspberry Pi 4, Pi Camera, GPS NEO-6M

Loop:
  1. Grab frame from moving camera (mounted on bicycle/vehicle)
  2. MobileNet SSD detects potholes at 15fps
  3. GPS NEO-6M tags each detection with coordinates + timestamp + severity
  4. Save photo evidence + GPS data to SQLite
  5. Batch-upload to Flask dashboard (city-wide heatmap)
"""
import cv2, time, logging, signal, sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from config    import (CAMERA_INDEX, FRAME_WIDTH, FRAME_HEIGHT, TARGET_FPS,
                        MODEL_PATH, PROTO_PATH, CONFIDENCE_THRESHOLD, DB_PATH)
from detector  import PotholeDetector
from gps_reader import GPSReader
from database  import init_db, get_conn, save_pothole
from uploader  import start_uploader

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("logs/pothole.log")],
)
logger = logging.getLogger("pothole.main")

MIN_DETECTION_GAP_SECONDS = 3    # Avoid duplicate entries for same pothole
SAVE_PHOTOS = True


def main():
    Path("logs").mkdir(exist_ok=True)
    Path("photos").mkdir(exist_ok=True)
    init_db(DB_PATH)
    conn = get_conn(DB_PATH)

    detector   = PotholeDetector(MODEL_PATH, PROTO_PATH, CONFIDENCE_THRESHOLD)
    gps        = GPSReader()
    start_uploader(conn)

    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS,          TARGET_FPS)

    if not cap.isOpened():
        logger.error("Camera not available.")
        return

    logger.info(f"🚗 Pothole Detector running | Camera {CAMERA_INDEX} | GPS active")

    last_saved    = 0
    total_found   = 0

    def shutdown(sig, frame):
        logger.info(f"Stopping. Total potholes recorded: {total_found}")
        cap.release(); cv2.destroyAllWindows(); gps.close(); conn.close()
        sys.exit(0)
    signal.signal(signal.SIGINT,  shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    while True:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.1)
            continue

        detections = detector.detect(frame)

        now = time.time()
        if detections and (now - last_saved) >= MIN_DETECTION_GAP_SECONDS:
            fix = gps.get_fix()
            if fix:
                for d in detections:
                    photo_path = ""
                    if SAVE_PHOTOS:
                        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                        photo_path = f"photos/pothole_{ts}_{d.severity}.jpg"
                        cv2.imwrite(photo_path, frame)

                    save_pothole(
                        conn, fix.latitude, fix.longitude, fix.altitude,
                        d.severity, d.confidence, d.area_pixels,
                        fix.speed_kmh, fix.satellites, photo_path
                    )
                    total_found += 1
                    logger.info(
                        f"🚧 Pothole [{d.severity.upper()}] @ "
                        f"{fix.latitude:.6f},{fix.longitude:.6f} "
                        f"conf={d.confidence:.0%} | Total: {total_found}"
                    )
                last_saved = now

        annotated = detector.draw(frame, detections)
        cv2.putText(annotated, f"Total recorded: {total_found}", (10, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0), 2)
        cv2.imshow("Pothole Detector", annotated)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    shutdown(None, None)


if __name__ == "__main__":
    main()
