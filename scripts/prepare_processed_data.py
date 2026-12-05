"""DVC stage 'prepare': raw CSV -> data/processed/train.csv and test.csv

Run from the project root:   python scripts/prepare_processed_data.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # make `src` importable

from src.data.load_data import load_raw
from src.data.preprocess import TARGET, clean, split
from src.utils.utils import ROOT, load_params
from src.utils.validate_data import validate_raw


def main():
    p = load_params()["data"]
    raw = load_raw(p["raw_path"])
    validate_raw(raw)

    df = clean(raw)
    X_train, X_test, y_train, y_test = split(df, p["test_size"], p["random_state"])

    out = ROOT / p["processed_dir"]
    out.mkdir(parents=True, exist_ok=True)
    X_train.assign(**{TARGET: y_train}).to_csv(out / "train.csv", index=False)
    X_test.assign(**{TARGET: y_test}).to_csv(out / "test.csv", index=False)
    print(f"Saved train ({len(X_train)}) and test ({len(X_test)}) to {out}")


if __name__ == "__main__":
    main()
