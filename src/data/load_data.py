"""Load the raw Telco CSV (notebook: 'Get data')."""
import sys

import pandas as pd

from src.utils.utils import ROOT


def load_raw(raw_path):
    path = ROOT / raw_path
    if not path.exists():
        sys.exit(f"\nERROR: raw data not found at {path}\n"
                 "Copy telco_churn.csv into data/raw/ (see README step 2).")
    return pd.read_csv(path)
