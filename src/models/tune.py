"""Hyperparameter tuning (notebook: GridSearchCV for LR, RandomizedSearchCV for XGBoost).

Not part of the DVC pipeline - run it when you want to re-check the best settings,
then copy the winning LR values into params.yaml.

Run from the project root:   python -m src.models.tune
"""
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline

from src.data.preprocess import TARGET
from src.features.build_features import build_preprocessor
from src.utils.utils import ROOT, data_version, load_params, setup_mlflow


def main():
    params = load_params()
    dp = params["data"]
    train = pd.read_csv(ROOT / dp["processed_dir"] / "train.csv")
    X_train, y_train = train.drop(columns=[TARGET]), train[TARGET]
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=dp["random_state"])
    mlflow = setup_mlflow(params["mlflow"]["experiment"])
    dv = data_version(dp["raw_path"])

    # LR: try every combination
    lr = Pipeline([("preprocess", build_preprocessor()), ("model", LogisticRegression(max_iter=2000))])
    grid = GridSearchCV(lr, param_grid={"model__C": [0.01, 0.1, 1, 10, 100],
                                        "model__class_weight": [None, "balanced"]},
                        cv=cv, scoring="roc_auc", n_jobs=-1)
    grid.fit(X_train, y_train)
    print("LR  best:", grid.best_params_, round(grid.best_score_, 4))
    with mlflow.start_run(run_name="LogReg_tuned"):
        mlflow.log_params(grid.best_params_)
        mlflow.log_metric("cv_roc_auc_mean", grid.best_score_)
        mlflow.set_tag("data_version", dv)

    # XGBoost: random search
    try:
        from xgboost import XGBClassifier
    except ImportError:
        print("xgboost not installed - skipping XGBoost tuning (pip install xgboost)")
        return
    xgb = Pipeline([("preprocess", build_preprocessor()),
                    ("model", XGBClassifier(eval_metric="logloss", random_state=42))])
    search = RandomizedSearchCV(xgb, param_distributions={
        "model__n_estimators": [100, 200, 300, 500],
        "model__learning_rate": [0.01, 0.03, 0.05, 0.1],
        "model__max_depth": [2, 3, 4, 5],
        "model__subsample": [0.7, 0.85, 1.0]},
        n_iter=25, cv=cv, scoring="roc_auc", random_state=42, n_jobs=-1)
    search.fit(X_train, y_train)
    print("XGB best:", search.best_params_, round(search.best_score_, 4))
    with mlflow.start_run(run_name="XGB_tuned"):
        mlflow.log_params(search.best_params_)
        mlflow.log_metric("cv_roc_auc_mean", search.best_score_)
        mlflow.set_tag("data_version", dv)


if __name__ == "__main__":
    main()
