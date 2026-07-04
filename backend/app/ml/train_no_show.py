import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score, precision_score, recall_score
import joblib
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "no_show_xgb.joblib")
FEATURE_COLS = ["age", "scheduling_gap_days", "prior_no_shows", "sms_reminder_sent", "is_weekend"]

def generate_synthetic_data(n_samples=10000):
    """
    Generate synthetic data mimicking the classic Kaggle No-Show dataset.
    Features:
    - age: 0 to 90
    - scheduling_gap_days: Days between booking and appointment (0 to 60)
    - prior_no_shows: Number of times patient missed an appointment before (0 to 5)
    - sms_reminder_sent: Binary flag if SMS was sent
    - is_weekend: Binary flag if appointment is on a weekend
    """
    logger.info(f"Generating {n_samples} synthetic training samples...")
    np.random.seed(42)
    
    age = np.random.randint(0, 90, n_samples)
    scheduling_gap_days = np.random.exponential(scale=10, size=n_samples).astype(int)
    prior_no_shows = np.random.choice([0, 1, 2, 3, 4, 5], p=[0.7, 0.15, 0.08, 0.04, 0.02, 0.01], size=n_samples)
    sms_reminder_sent = np.random.choice([0, 1], p=[0.4, 0.6], size=n_samples)
    is_weekend = np.random.choice([0, 1], p=[0.8, 0.2], size=n_samples)
    
    # Define a base probability for no-show
    # People who book far in advance, have prior no-shows, and don't get SMS are more likely to no-show.
    base_logits = -2.0 + (scheduling_gap_days * 0.05) + (prior_no_shows * 0.8) - (sms_reminder_sent * 0.5) + (is_weekend * 0.3)
    
    # Sigmoid function to get probability
    probs = 1 / (1 + np.exp(-base_logits))
    
    # Generate labels based on probabilities
    no_show = np.random.binomial(1, probs)
    
    df = pd.DataFrame({
        "age": age,
        "scheduling_gap_days": scheduling_gap_days,
        "prior_no_shows": prior_no_shows,
        "sms_reminder_sent": sms_reminder_sent,
        "is_weekend": is_weekend,
        "no_show": no_show
    })
    
    return df

def train_and_save_model():
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    df = generate_synthetic_data()
    
    X = df[FEATURE_COLS]
    y = df["no_show"]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    logger.info("Training XGBoost Classifier...")
    model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=4,
        learning_rate=0.1,
        random_state=42,
        use_label_encoder=False,
        eval_metric='logloss'
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)[:, 1]
    
    acc = accuracy_score(y_test, preds)
    roc = roc_auc_score(y_test, probs)
    prec = precision_score(y_test, preds)
    rec = recall_score(y_test, preds)
    
    logger.info(f"--- Model Evaluation ---")
    logger.info(f"Accuracy:  {acc:.4f}")
    logger.info(f"ROC-AUC:   {roc:.4f}")
    logger.info(f"Precision: {prec:.4f}")
    logger.info(f"Recall:    {rec:.4f}")
    
    # Save model
    joblib.dump(model, MODEL_PATH)
    logger.info(f"Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    train_and_save_model()
