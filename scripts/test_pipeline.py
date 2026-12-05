"""Quick checks that the features and pipeline work, using made-up rows (no real data needed).

Run from the project root:   python scripts/test_pipeline.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from src.data.preprocess import clean
from src.features.build_features import add_features
from src.models.train import build_model


def fake_raw(n=200, seed=0):
    rng = np.random.default_rng(seed)
    yn = lambda: rng.choice(["Yes", "No"], n)
    tenure = rng.integers(0, 72, n)
    monthly = rng.uniform(18, 119, n).round(2)
    total = (monthly * tenure).round(2).astype(object)
    total[tenure == 0] = " "
    return pd.DataFrame({
        "customerID": [f"C{i}" for i in range(n)], "gender": rng.choice(["Male", "Female"], n),
        "SeniorCitizen": rng.integers(0, 2, n), "Partner": yn(), "Dependents": yn(), "tenure": tenure,
        "PhoneService": yn(), "MultipleLines": yn(),
        "InternetService": rng.choice(["DSL", "Fiber optic", "No"], n),
        "OnlineSecurity": yn(), "OnlineBackup": yn(), "DeviceProtection": yn(), "TechSupport": yn(),
        "StreamingTV": yn(), "StreamingMovies": yn(),
        "Contract": rng.choice(["Month-to-month", "One year", "Two year"], n), "PaperlessBilling": yn(),
        "PaymentMethod": rng.choice(["Electronic check", "Mailed check",
                                     "Bank transfer (automatic)", "Credit card (automatic)"], n),
        "MonthlyCharges": monthly, "TotalCharges": total, "Churn": yn(),
    })


def test_clean():
    df = clean(fake_raw())
    assert "customerID" not in df and "gender" not in df and "Churn" not in df
    assert df["TotalCharges"].isna().sum() == 0
    assert set(df["Churn_num"].unique()) <= {0, 1}


def test_features():
    X = add_features(clean(fake_raw()).drop(columns=["Churn_num"]))
    for col in ["num_services", "avg_monthly_spend", "charge_change", "is_new", "autopay"]:
        assert col in X, col
    assert X.isna().sum().sum() == 0


def test_pipeline_fits_and_predicts():
    df = clean(fake_raw())
    X, y = df.drop(columns=["Churn_num"]), df["Churn_num"]
    params = {"C": 0.1, "class_weight": "balanced", "max_iter": 2000}
    model = build_model(params).fit(X, y)
    p = model.predict_proba(X.head(3))[:, 1]
    assert ((p >= 0) & (p <= 1)).all()


if __name__ == "__main__":
    for t in [test_clean, test_features, test_pipeline_fits_and_predicts]:
        t()
        print("PASS", t.__name__)
