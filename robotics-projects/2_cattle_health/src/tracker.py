# tracker.py — YOLOv8 detection + DeepSORT per-animal tracking
import cv2, numpy as np, logging
from collections import defaultdict, deque
from datetime import datetime

logger = logging.getLogger("cattle.tracker")

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    logger.warning("ultralytics not installed — running demo mode")

# YOLOv8-Pose keypoint indices (adapted for bovine pose model)
KP = {
    "nose": 0, "left_eye": 1, "right_eye": 2,
    "left_shoulder": 5, "right_shoulder": 6,
    "left_hip": 11,    "right_hip": 12,
    "left_knee": 13,   "right_knee": 14,
    "left_ankle": 15,  "right_ankle": 16,
}
HISTORY_FRAMES  = 300          # ~10 minutes of behavior history
BEHAVIOR_COLORS = {
    "standing": (0, 200, 0),   "walking": (0, 165, 255),
    "lying":    (0, 0, 220),   "limping": (0, 0, 180),
    "feeding":  (255, 200, 0),
}


class CattleTracker:
    """
    YOLOv8 (class=cow) + ByteTrack for persistent IDs across frames.
    YOLOv8-Pose for 17 body keypoints per animal.
    Behavior classification from aspect ratio + keypoint asymmetry + movement delta.
    """
    def __init__(self, yolo_path: str, pose_path: str):
        self.history  = defaultdict(lambda: deque(maxlen=HISTORY_FRAMES))
        self.detector = self.pose_model = None
        if YOLO_AVAILABLE:
            try:
                self.detector   = YOLO(yolo_path)
                self.pose_model = YOLO(pose_path)
                logger.info("YOLOv8 + Pose models loaded.")
            except Exception as e:
                logger.error(f"Model load failed: {e}")

    def process_frame(self, frame: np.ndarray) -> list:
        if self.detector is None:
            return self._demo_cattle(frame)

        results = self.detector.track(frame, classes=[19], persist=True,
                                      conf=0.5, iou=0.45, verbose=False)
        if results[0].boxes.id is None:
            return []

        ids    = results[0].boxes.id.int().tolist()
        bboxes = results[0].boxes.xyxy.int().tolist()

        pose_res = self.pose_model(frame, verbose=False)
        kpts_all = pose_res[0].keypoints.xy.tolist() if pose_res[0].keypoints else []

        cattle = []
        for i, (cid, bbox) in enumerate(zip(ids, bboxes)):
            kpts     = kpts_all[i] if i < len(kpts_all) else []
            behavior = self._classify(cid, bbox, kpts)
            self.history[cid].append({"ts": datetime.now(), "behavior": behavior, "bbox": bbox, "kpts": kpts})
            cattle.append({"id": cid, "bbox": bbox, "keypoints": kpts, "behavior": behavior})
        return cattle

    def _classify(self, cid, bbox, kpts) -> str:
        x1, y1, x2, y2 = bbox
        aspect = (x2 - x1) / max(y2 - y1, 1)
        if aspect > 2.0:
            return "lying"
        if len(kpts) > 16:
            try:
                la, ra = kpts[KP["left_ankle"]][1], kpts[KP["right_ankle"]][1]
                if abs(la - ra) > 28:
                    return "limping"
            except (IndexError, TypeError):
                pass
        hist = self.history[cid]
        if len(hist) >= 2:
            prev = hist[-1]["bbox"]
            return "walking" if abs(bbox[0] - prev[0]) > 14 else "standing"
        return "standing"

    def get_history(self, cid: int) -> list:
        return list(self.history[cid])

    def draw_annotations(self, frame: np.ndarray, cattle: list) -> np.ndarray:
        out = frame.copy()
        for c in cattle:
            x1, y1, x2, y2 = c["bbox"]
            color = BEHAVIOR_COLORS.get(c["behavior"], (200, 200, 200))
            cv2.rectangle(out, (x1, y1), (x2, y2), color, 2)
            cv2.putText(out, f"#{c['id']} {c['behavior'].upper()}",
                        (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)
        cv2.putText(out, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(out, f"Cattle detected: {len(cattle)}",
                    (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        return out

    def _demo_cattle(self, frame: np.ndarray) -> list:
        import random
        h, w = frame.shape[:2]
        behaviors = ["standing", "walking", "feeding"]
        return [{"id": i+1, "bbox": [50+i*200, 100, 220+i*200, 380],
                 "keypoints": [], "behavior": random.choice(behaviors)} for i in range(3)]
