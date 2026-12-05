"""Cleaning and splitting (notebook cells: TotalCharges fix, drop useless columns, target, split)."""
import pandas as pd
from sklearn.model_selection import train_test_split

DROP_COLUMNS = ["customerID", "gender"]     # chosen in the notebook as not useful
TARGET = "Churn_num"


def clean(df):
    df = df.copy()
    # 11 blank TotalCharges = new customers not billed yet -> 0
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0.0)
    df[TARGET] = (df["Churn"] == "Yes").astype(int)
    df = df.drop(columns=DROP_COLUMNS + ["Churn"])
    return df


def split(df, test_size, random_state):
    X = df.drop(columns=[TARGET])
    y = df[TARGET]
    # split BEFORE feature engineering / scaling to prevent data leakage
    return train_test_split(X, y, test_size=test_size, stratify=y, random_state=random_state)
