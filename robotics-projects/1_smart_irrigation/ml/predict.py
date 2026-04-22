# predict.py — Load model and predict irrigation duration
import pickle, logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)
MODEL_PATH = Path(__file__).parent / "model.pkl"
ENC_PATH   = Path(__file__).parent / "label_encoder.pkl"
FALLBACK   = {"wheat": 180, "rice": 300, "cotton": 150, "maize": 200}


class IrrigationPredictor:
    def __init__(self):
        self.model = self.le = None
        try:
            with open(MODEL_PATH, "rb") as f: self.model = pickle.load(f)
            with open(ENC_PATH,   "rb") as f: self.le    = pickle.load(f)
            logger.info("ML model loaded.")
        except FileNotFoundError:
            logger.warning("Model not found — run ml/train_model.py first. Using fallbacks.")

    def predict_duration(self, crop: str, current_moisture: float,
                         temperature: float, target_moisture: float) -> int:
        if self.model is None:
            return FALLBACK.get(crop, 180)
        try:
            enc     = self.le.transform([crop])[0]
            deficit = max(0.0, target_moisture - current_moisture)
            hour    = datetime.now().hour
            secs    = int(self.model.predict([[enc, current_moisture, target_moisture,
                                               deficit, temperature, hour]])[0])
            return max(30, min(600, secs))
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return FALLBACK.get(crop, 180)
