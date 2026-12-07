"""Shared helpers: project paths, params.yaml, MLflow setup."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]          # project root (telco_churn_mlops/)
MODEL_DIR = ROOT / "src" / "serving" / "model"
MODEL_PATH = MODEL_DIR / "model.pkl"
REPORTS_DIR = ROOT / "reports"


def load_params(path=ROOT / "params.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)


def setup_mlflow(experiment):
    """Shared server if MLFLOW_TRACKING_URI is set (plus MLFLOW_TRACKING_TOKEN for a private Space),
    otherwise the local mlflow.db file."""
    import os
    import mlflow
    uri = os.getenv("MLFLOW_TRACKING_URI") or "sqlite:///" + (ROOT / "mlflow.db").as_posix()
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment(experiment)
    return mlflow


def data_version(raw_path):
    """md5 of the raw data from its .dvc file (same idea as the notebook)."""
    import re
    dvc_file = Path(str(ROOT / raw_path) + ".dvc")
    if dvc_file.exists():
        m = re.search(r"md5:\s*(\w+)", dvc_file.read_text())
        if m:
            return m.group(1)
    return "untracked"
