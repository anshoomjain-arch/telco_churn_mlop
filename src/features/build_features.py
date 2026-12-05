"""Feature engineering + preprocessing (notebook: add_features, scaling, encoding).

The notebook did scaling and get_dummies by hand. Here the same steps are wrapped in a
scikit-learn Pipeline so the API runs exactly the same steps, and cross-validation has no leakage.
"""
import pandas as pd
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

service_cols = ["PhoneService", "MultipleLines", "OnlineSecurity", "OnlineBackup",
                "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"]

scale_cols = ["tenure", "MonthlyCharges", "TotalCharges",
              "avg_monthly_spend", "charge_change"]


def add_features(X):
    X = X.copy()                                                    # don't touch the original

    # safety for raw API input: blank TotalCharges -> 0
    X["TotalCharges"] = pd.to_numeric(X["TotalCharges"], errors="coerce").fillna(0.0)

    # 1. number of services (count the "Yes" values across the service columns)
    X["num_services"] = (X[service_cols] == "Yes").sum(axis=1)

    # 2. real average monthly spend (tenure 0 -> use 1 to avoid dividing by zero)
    X["avg_monthly_spend"] = X["TotalCharges"] / X["tenure"].replace(0, 1)

    # 3. charge increase = current bill - real average
    X["charge_change"] = X["MonthlyCharges"] - X["avg_monthly_spend"]

    # 4. new customer (6 months or less)
    X["is_new"] = (X["tenure"] <= 6).astype(int)

    # 5. autopay (PaymentMethod contains the word "automatic")
    X["autopay"] = X["PaymentMethod"].str.contains("automatic").astype(int)

    return X


def build_preprocessor():
    """add_features -> scale continuous columns -> one-hot encode text columns."""
    from sklearn.pipeline import Pipeline

    encode_scale = ColumnTransformer([
        ("scale", StandardScaler(), scale_cols),
        ("encode", OneHotEncoder(handle_unknown="ignore"),
         make_column_selector(dtype_exclude="number")),
    ], remainder="passthrough")       # SeniorCitizen, num_services, is_new, autopay pass through

    return Pipeline([
        ("features", FunctionTransformer(add_features)),
        ("prep", encode_scale),
    ])
