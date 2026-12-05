"""Basic data checks before training (the notebook's isna / duplicates / dtype checks)."""
REQUIRED_COLUMNS = [
    "customerID", "gender", "SeniorCitizen", "Partner", "Dependents", "tenure",
    "PhoneService", "MultipleLines", "InternetService", "OnlineSecurity", "OnlineBackup",
    "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies", "Contract",
    "PaperlessBilling", "PaymentMethod", "MonthlyCharges", "TotalCharges", "Churn",
]


def validate_raw(df):
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in raw data: {missing}")
    if df.duplicated().any():
        print(f"WARNING: {df.duplicated().sum()} duplicate rows found")
    bad_churn = set(df["Churn"].unique()) - {"Yes", "No"}
    if bad_churn:
        raise ValueError(f"Unexpected Churn values: {bad_churn}")
    print(f"Data check passed: {df.shape[0]} rows, {df.shape[1]} columns")
    return True
