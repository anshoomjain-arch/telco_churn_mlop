"""DVC stage 'train': fit the final model, log to MLflow, save src/serving/model/model.pkl

Run from the project root:   python -m src.models.train
"""
import json

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline

from src.data.preprocess import TARGET
from src.features.build_features import build_preprocessor
from src.utils.utils import MODEL_DIR, MODEL_PATH, REPORTS_DIR, ROOT, data_version, load_params, setup_mlflow


def build_model(tp):
    return Pipeline([
        ("preprocess", build_preprocessor()),
        ("model", LogisticRegression(C=tp["C"], class_weight=tp["class_weight"],
                                     max_iter=tp["max_iter"])),
    ])


def main():
    params = load_params()
    tp, dp = params["train"], params["data"]

    train = pd.read_csv(ROOT / dp["processed_dir"] / "train.csv")
    X_train, y_train = train.drop(columns=[TARGET]), train[TARGET]

    pipe = build_model(tp)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=dp["random_state"])
    scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="roc_auc")
    print(f"CV ROC-AUC: {scores.mean():.4f} +/- {scores.std():.4f}")

    pipe.fit(X_train, y_train)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, MODEL_PATH)
    print("Saved", MODEL_PATH)

    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / "cv_metrics.json").write_text(json.dumps(
        {"cv_roc_auc_mean": round(scores.mean(), 4), "cv_roc_auc_std": round(scores.std(), 4)}, indent=2))

    mlflow = setup_mlflow(params["mlflow"]["experiment"])
    with mlflow.start_run(run_name="train_LogReg"):
        mlflow.log_params({k: v for k, v in tp.items()})
        mlflow.log_metric("cv_roc_auc_mean", scores.mean())
        mlflow.log_metric("cv_roc_auc_std", scores.std())
        mlflow.set_tag("data_version", data_version(dp["raw_path"]))
        mlflow.sklearn.log_model(sk_model=pipe, name="model", serialization_format="cloudpickle")


if __name__ == "__main__":
    main()
