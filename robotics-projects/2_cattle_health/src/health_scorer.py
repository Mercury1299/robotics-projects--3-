# health_scorer.py — Per-animal health scoring (0–100)
"""
Score deductions:
  Lying too long (>45 min)      -25 pts
  Limping detected              -30 pts
  Low activity (2h+)            -20 pts
  Heat stress (>35°C)           -10 pts
  Head drooping posture         -15 pts
"""
import logging
from datetime import datetime, timedelta
logger = logging.getLogger("cattle.scorer")

LYING_MINUTES = 45
ACTIVITY_WIN  = 120      # minutes
HEAT_TEMP     = 35.0

SEVERITY = {(80, 101): "healthy", (60, 80): "monitor",
            (40, 60): "concerning", (0, 40): "urgent"}

RECOMMENDATIONS = {
    "lying_too_long":   "Check if animal can stand; possible lameness or metabolic issue.",
    "limping_detected": "Inspect hooves for injury, foot rot, or foreign body.",
    "low_activity":     "Check feeding access — pain or illness can reduce movement.",
    "heat_stress":      "Ensure adequate water and shade; consider misting.",
    "head_drooping":    "Possible fever/weakness — check temperature and call vet.",
}


class HealthScorer:
    def score(self, cattle_id, pose_keypoints, bbox, behavior_history, env_data) -> dict:
        pts, flags, deductions = 100, [], []

        # 1 Lying too long
        lying_min = self._continuous_lying(behavior_history)
        if lying_min >= LYING_MINUTES:
            pen = min(30, int(lying_min / 9))
            pts -= pen; flags.append("lying_too_long")
            deductions.append(f"Lying {lying_min:.0f}min (-{pen})")

        # 2 Limping
        recent = [h["behavior"] for h in behavior_history[-30:]]
        limp_n = recent.count("limping")
        if limp_n >= 5:
            pts -= 30; flags.append("limping_detected")
            deductions.append(f"Limping {limp_n}/30 frames (-30)")

        # 3 Low activity
        active_frac = self._activity_fraction(behavior_history, ACTIVITY_WIN)
        if active_frac < 0.05:
            pts -= 20; flags.append("low_activity")
            deductions.append("Low activity 2h (-20)")

        # 4 Heat stress
        temp = env_data.get("temperature_celsius", 25)
        if temp >= HEAT_TEMP:
            pen = min(10, int((temp - HEAT_TEMP) * 2))
            pts -= pen; flags.append("heat_stress")
            deductions.append(f"Temp {temp}°C (-{pen})")

        # 5 Head drooping
        if self._head_drooping(pose_keypoints):
            pts -= 15; flags.append("head_drooping")
            deductions.append("Head drooping (-15)")

        pts = max(0, min(100, pts))
        severity = next((v for (lo, hi), v in SEVERITY.items() if lo <= pts < hi), "urgent")
        reason   = "; ".join(deductions) if deductions else "All vitals normal"
        recs     = [RECOMMENDATIONS[f] for f in flags if f in RECOMMENDATIONS]

        return {"cattle_id": cattle_id, "score": pts, "severity": severity,
                "reason": reason, "flags": flags, "recommendations": recs,
                "timestamp": datetime.now().isoformat()}

    def _continuous_lying(self, hist) -> float:
        count = 0
        for h in reversed(hist):
            if h["behavior"] == "lying": count += 1
            else: break
        return (count * 2) / 60      # 2s per frame → minutes

    def _activity_fraction(self, hist, minutes) -> float:
        cutoff = datetime.now() - timedelta(minutes=minutes)
        window = [h for h in hist if h["ts"] >= cutoff]
        if not window: return 1.0
        return sum(1 for h in window if h["behavior"] in ("walking","feeding")) / len(window)

    def _head_drooping(self, kpts) -> bool:
        if not kpts or len(kpts) < 7: return False
        try:
            nose_y = kpts[0][1]
            shldr_y = (kpts[5][1] + kpts[6][1]) / 2
            return nose_y > shldr_y + 50
        except (IndexError, TypeError):
            return False
