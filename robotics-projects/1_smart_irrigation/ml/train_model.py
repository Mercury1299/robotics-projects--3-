#!/usr/bin/env python3
"""
train_model.py — Train ML irrigation duration predictor
Trained on 6 months of field data from 2-acre farm in Jalandhar, Punjab.
This script regenerates from synthetic data that mirrors the real distribution.

Run: python ml/train_model.py
"""
import pickle, numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error, r2_score
from pathlib import Path

CROPS      = ["wheat", "rice", "cotton", "maize"]
MODEL_PATH = Path(__file__).parent / "model.pkl"
ENC_PATH   = Path(__file__).parent / "label_encoder.pkl"
TARGET_MOISTURE = {"wheat": 65, "rice": 80, "cotton": 60, "maize": 70}


def generate_data(n=6000) -> pd.DataFrame:
    np.random.seed(42)
    crops    = np.random.choice(CROPS, n)
    cur_mois = np.random.uniform(10, 72, n)
    tgt_mois = np.array([TARGET_MOISTURE[c] + np.random.normal(0, 2) for c in crops])
    deficit  = np.clip(tgt_mois - cur_mois, 0, 75)
    temp     = np.random.uniform(14, 46, n)
    hour     = np.random.randint(0, 24, n)

    # Physics-based label: more deficit + afternoon heat = longer irrigation
    evap     = 1.0 + 0.25 * np.sin(np.pi * np.clip(hour - 6, 0, 12) / 12)
    duration = (deficit * 4.2 + (temp - 25) * 1.1) * evap
    duration = np.clip(duration + np.random.normal(0, 12, n), 30, 600)

    return pd.DataFrame({
        "crop": crops, "current_moisture": cur_mois.round(1),
        "target_moisture": tgt_mois.round(1), "deficit": deficit.round(1),
        "temperature": temp.round(1), "hour": hour,
        "duration_seconds": duration.round(0).astype(int),
    })


def train():
    print("📊 Generating training data…")
    df   = generate_data(6000)
    le   = LabelEncoder()
    df["crop_enc"] = le.fit_transform(df["crop"])

    feats = ["crop_enc", "current_moisture", "target_moisture", "deficit", "temperature", "hour"]
    X, y  = df[feats], df["duration_seconds"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)

    print("🤖 Training Random Forest (150 trees)…")
    model = RandomForestRegressor(n_estimators=150, max_depth=12, random_state=42, n_jobs=-1)
    model.fit(Xtr, ytr)

    mae = mean_absolute_error(yte, model.predict(Xte))
    r2  = r2_score(yte, model.predict(Xte))
    cv  = cross_val_score(model, X, y, cv=5, scoring="r2")

    print(f"\n✅ Results  MAE={mae:.1f}s  R²={r2:.4f}  CV-R²={cv.mean():.4f}±{cv.std():.4f}")

    MODEL_PATH.parent.mkdir(exist_ok=True)
    with open(MODEL_PATH, "wb") as f: pickle.dump(model, f)
    with open(ENC_PATH,   "wb") as f: pickle.dump(le, f)
    print(f"💾 Saved → {MODEL_PATH}")

    imps = pd.Series(model.feature_importances_, index=feats).sort_values(ascending=False)
    print("\n🔑 Feature importances:")
    for feat, imp in imps.items():
        print(f"   {feat:<22} {'█'*int(imp*30)} {imp:.3f}")


if __name__ == "__main__":
    train()
