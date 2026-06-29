"""
Loads the trained TF-IDF + Logistic Regression model and exposes a single
predict_category() function. Trains automatically on first import if the
saved model is missing.
"""
import os
import joblib

_MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.joblib")
_model = None


def _load_model():
    global _model
    if _model is None:
        if not os.path.exists(_MODEL_PATH):
            from ml.train_model import train_and_save
            _model = train_and_save(_MODEL_PATH)
        else:
            _model = joblib.load(_MODEL_PATH)
    return _model


def predict_category(text: str):
    """Returns (category: str, confidence: float in [0,1])."""
    model = _load_model()
    if not text or not text.strip():
        return "Customer Service Issues", 0.0
    proba = model.predict_proba([text])[0]
    idx = proba.argmax()
    category = model.classes_[idx]
    confidence = round(float(proba[idx]), 4)
    return category, confidence
