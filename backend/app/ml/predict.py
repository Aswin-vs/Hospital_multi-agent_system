import joblib
import os
import pandas as pd
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "no_show_xgb.joblib")
FEATURE_COLS = ["age", "scheduling_gap_days", "prior_no_shows", "sms_reminder_sent", "is_weekend"]

# Cache the model in memory
_model = None

def load_model():
    global _model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model not found at {MODEL_PATH}. Please run train_no_show.py first.")
        logger.info(f"Loading XGBoost model from {MODEL_PATH}")
        _model = joblib.load(MODEL_PATH)
    return _model

def predict_no_show(features: Dict[str, Any]) -> float:
    """
    Predicts the probability of a patient not showing up to an appointment.
    
    Args:
        features: Dictionary containing:
            - age (int)
            - scheduling_gap_days (int)
            - prior_no_shows (int)
            - sms_reminder_sent (int: 0 or 1)
            - is_weekend (int: 0 or 1)
            
    Returns:
        float: Probability of no-show (0.0 to 1.0)
    """
    model = load_model()
    
    # Convert input to DataFrame
    df = pd.DataFrame([features])
    
    # Ensure columns match expected features exactly
    for col in FEATURE_COLS:
        if col not in df.columns:
            df[col] = 0
            
    df = df[FEATURE_COLS]
    
    # Get probability of class 1 (no-show)
    prob = model.predict_proba(df)[0][1]
    return float(prob)
