#!/usr/bin/env python3
"""
main.py — AI Cattle Health Monitoring System
Author : Bhuvan Puri | GitHub: github.com/Mercury1299
Hardware: NVIDIA Jetson Nano, USB/CSI Camera, SHT31 Temp+Humidity Sensor

Loop:
  1. Capture frame from shed camera
  2. YOLOv8 detects cattle + ByteTrack assigns persistent IDs
  3. YOLOv8-Pose extracts 17 body keypoints per animal
  4. HealthScorer combines behavior history + env sensors → score/100
  5. If score < 60 → save photo + send WhatsApp alert to farmer
"""
import cv2, time, logging, threading, sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from config        import (CAMERA_INDEX, FRAME_WIDTH, FRAME_HEIGHT, TARGET_FPS,
                            PROCESS_EVERY_N_FRAMES, YOLO_MODEL_PATH, POSE_MODEL_PATH,
                            ALERT_SCORE_THRESHOLD, MIN_ALERT_INTERVAL_HOURS)
from tracker       import CattleTracker
from health_scorer import HealthScorer
from sensor_reader import EnvironmentSensor
sys.path.insert(0, str(Path(__file__).parent.parent / "alerts"))
from alert_system  import WhatsAppAlerter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("logs/cattle.log")],
)
logger = logging.getLogger("cattle.main")


def main():
    Path("logs").mkdir(exist_ok=True)
    Path("alerts").mkdir(exist_ok=True)

    tracker  = CattleTracker(YOLO_MODEL_PATH, POSE_MODEL_PATH)
    scorer   = HealthScorer()
    alerter  = WhatsAppAlerter()
    env_sens = EnvironmentSensor()

    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS,          TARGET_FPS)

    if not cap.isOpened():
        logger.error("Cannot open camera. Check CAMERA_INDEX in config.py")
        return

    logger.info(f"🐄 Cattle Monitor started | Camera {CAMERA_INDEX} | {FRAME_WIDTH}×{FRAME_HEIGHT}@{TARGET_FPS}fps")

    frame_n        = 0
    last_alerts    = {}      # cattle_id → datetime of last alert

    while True:
        ret, frame = cap.read()
        if not ret:
            logger.warning("Frame grab failed — retrying in 1s")
            time.sleep(1)
            continue

        frame_n += 1
        if frame_n % PROCESS_EVERY_N_FRAMES != 0:
            continue

        cattle_list = tracker.process_frame(frame)
        env_data    = env_sens.read()

        for c in cattle_list:
            cid = c["id"]
            hs  = scorer.score(
                cattle_id        = cid,
                pose_keypoints   = c["keypoints"],
                bbox             = c["bbox"],
                behavior_history = tracker.get_history(cid),
                env_data         = env_data,
            )

            now        = datetime.now()
            last       = last_alerts.get(cid)
            hours_ago  = (now - last).total_seconds() / 3600 if last else 999

            if hs["score"] < ALERT_SCORE_THRESHOLD and hours_ago >= MIN_ALERT_INTERVAL_HOURS:
                logger.warning(f"⚠️  Cattle #{cid} score={hs['score']}/100 — {hs['reason']}")
                x1, y1, x2, y2 = c["bbox"]
                photo           = frame[y1:y2, x1:x2]
                photo_path      = f"alerts/cattle_{cid}_{now:%Y%m%d_%H%M%S}.jpg"
                cv2.imwrite(photo_path, photo)

                threading.Thread(
                    target  = alerter.send_health_alert,
                    args    = (cid, hs, photo_path, env_data),
                    daemon  = True,
                ).start()
                last_alerts[cid] = now

        annotated = tracker.draw_annotations(frame, cattle_list)
        cv2.imshow("Cattle Health Monitor", annotated)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    logger.info("Monitor stopped.")


if __name__ == "__main__":
    main()
