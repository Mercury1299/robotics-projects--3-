# detector.py — MobileNet SSD pothole detection at 15fps
"""
Uses a custom-trained MobileNet SSD (Caffe) model to detect potholes
and road cracks from a moving camera at 15fps on Raspberry Pi 4.

Falls back to contour-based detection when model file is not present
(useful for testing without the trained weights).
"""
import cv2, numpy as np, logging
from pathlib import Path
from dataclasses import dataclass
from typing import List

logger = logging.getLogger("pothole.detector")


@dataclass
class Detection:
    confidence: float
    bbox: tuple          # (x1, y1, x2, y2)
    severity: str        # minor / moderate / severe
    area_pixels: int
    center_x: int
    center_y: int


class PotholeDetector:
    """
    Primary: MobileNet SSD custom model (Caffe)
    Fallback: OpenCV contour-based road crack detection
    """
    def __init__(self, model_path: str, proto_path: str, conf_threshold: float = 0.45):
        self.conf_threshold = conf_threshold
        self.net = None
        self._load_model(model_path, proto_path)

    def _load_model(self, model_path: str, proto_path: str):
        if Path(model_path).exists() and Path(proto_path).exists():
            try:
                self.net = cv2.dnn.readNetFromCaffe(proto_path, model_path)
                logger.info("MobileNet SSD model loaded.")
            except Exception as e:
                logger.error(f"Model load failed: {e} — using contour fallback")
        else:
            logger.warning(f"Model files not found at {model_path} — using contour fallback")

    def detect(self, frame: np.ndarray) -> List[Detection]:
        if self.net is not None:
            return self._dnn_detect(frame)
        return self._contour_detect(frame)

    def _dnn_detect(self, frame: np.ndarray) -> List[Detection]:
        h, w = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(
            cv2.resize(frame, (300, 300)), 0.007843,
            (300, 300), 127.5, swapRB=True
        )
        self.net.setInput(blob)
        detections = self.net.forward()
        results = []

        for i in range(detections.shape[2]):
            conf = float(detections[0, 0, i, 2])
            if conf < self.conf_threshold:
                continue
            x1 = int(detections[0, 0, i, 3] * w)
            y1 = int(detections[0, 0, i, 4] * h)
            x2 = int(detections[0, 0, i, 5] * w)
            y2 = int(detections[0, 0, i, 6] * h)
            area = max(1, (x2 - x1) * (y2 - y1))
            results.append(Detection(
                confidence  = round(conf, 3),
                bbox        = (x1, y1, x2, y2),
                severity    = self._classify_severity(area),
                area_pixels = area,
                center_x    = (x1 + x2) // 2,
                center_y    = (y1 + y2) // 2,
            ))
        return results

    def _contour_detect(self, frame: np.ndarray) -> List[Detection]:
        """Fallback: detect dark road damage via adaptive thresholding + contours."""
        gray   = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur   = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.adaptiveThreshold(blur, 255,
                    cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
        kernel  = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)
        contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        results = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 500:
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            M = cv2.moments(cnt)
            cx = int(M["m10"] / M["m00"]) if M["m00"] else x + w // 2
            cy = int(M["m01"] / M["m00"]) if M["m00"] else y + h // 2
            results.append(Detection(
                confidence  = 0.75,
                bbox        = (x, y, x + w, y + h),
                severity    = self._classify_severity(int(area)),
                area_pixels = int(area),
                center_x    = cx, center_y    = cy,
            ))
        return results

    def _classify_severity(self, area: int) -> str:
        if area < 2000:   return "minor"
        if area < 8000:   return "moderate"
        return "severe"

    def draw(self, frame: np.ndarray, detections: List[Detection]) -> np.ndarray:
        colors = {"minor": (0, 255, 255), "moderate": (0, 165, 255), "severe": (0, 0, 220)}
        out = frame.copy()
        for d in detections:
            x1, y1, x2, y2 = d.bbox
            color = colors.get(d.severity, (200, 200, 0))
            cv2.rectangle(out, (x1, y1), (x2, y2), color, 2)
            label = f"{d.severity.upper()}  {d.confidence:.0%}"
            cv2.putText(out, label, (x1, y1 - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        cv2.putText(out, f"Potholes: {len(detections)}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        return out
