"""DVC stage 'evaluate': score the saved model ONCE on the test set, write reports/metrics.json

Run from the project root:   python -m src.models.evaluate
"""
import json

import joblib
import pandas as pd
from sklearn.metrics import (classification_report, f1_score, precision_score,
                             recall_score, roc_auc_score)

from src.data.preprocess import TARGET
from src.utils.utils import MODEL_PATH, REPORTS_DIR, ROOT, data_version, load_params, setup_mlflow


def main():
    params = load_params()
    t = params["train"]["threshold"]

    test = pd.read_csv(ROOT / params["data"]["processed_dir"] / "test.csv")
    X_test, y_test = test.drop(columns=[TARGET]), test[TARGET]

    model = joblib.load(MODEL_PATH)
    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= t).astype(int)

    print(classification_report(y_test, pred))
    metrics = {
        "test_roc_auc": round(roc_auc_score(y_test, proba), 4),
        "test_recall": round(recall_score(y_test, pred), 4),
        "test_precision": round(precision_score(y_test, pred), 4),
        "test_f1": round(f1_score(y_test, pred), 4),
        "threshold": t,
    }
    print(metrics)

    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2))

    mlflow = setup_mlflow(params["mlflow"]["experiment"])
    with mlflow.start_run(run_name="evaluate_LogReg"):
        mlflow.log_metrics({k: v for k, v in metrics.items() if k != "threshold"})
        mlflow.log_param("threshold", t)
        mlflow.set_tag("data_version", data_version(params["data"]["raw_path"]))


if __name__ == "__main__":
    main()
