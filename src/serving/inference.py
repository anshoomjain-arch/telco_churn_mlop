"""Load the saved pipeline once and predict for raw customer rows."""
import joblib
import pandas as pd

from src.utils.utils import MODEL_PATH, load_params

_model = None


def get_model():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise RuntimeError(f"{MODEL_PATH} not found. Run the pipeline first (dvc repro).")
        _model = joblib.load(MODEL_PATH)
    return _model


def get_threshold():
    try:
        return load_params()["train"]["threshold"]
    except Exception:
        return 0.5


def predict_one(customer: dict):
    p = float(get_model().predict_proba(pd.DataFrame([customer]))[:, 1][0])
    t = get_threshold()
    return {"churn_probability": round(p, 4), "churn": p >= t, "threshold": t}
