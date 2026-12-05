"""Send two sample customers to the running API.

Start the API first (another window):   uvicorn src.app.main:app
Then run:                                python scripts/test_fastapi.py
Other address (Docker / Lambda URL):     python scripts/test_fastapi.py https://your-url
"""
import json
import sys
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000").rstrip("/")

customers = {
    "RISKY (new, month-to-month, fiber, e-check)": {
        "SeniorCitizen": 0, "Partner": "No", "Dependents": "No", "tenure": 2,
        "PhoneService": "Yes", "MultipleLines": "No", "InternetService": "Fiber optic",
        "OnlineSecurity": "No", "OnlineBackup": "No", "DeviceProtection": "No",
        "TechSupport": "No", "StreamingTV": "No", "StreamingMovies": "No",
        "Contract": "Month-to-month", "PaperlessBilling": "Yes",
        "PaymentMethod": "Electronic check", "MonthlyCharges": 75.5, "TotalCharges": 151.0},
    "SAFE  (70 months, 2-year, autopay)": {
        "SeniorCitizen": 0, "Partner": "Yes", "Dependents": "Yes", "tenure": 70,
        "PhoneService": "Yes", "MultipleLines": "Yes", "InternetService": "DSL",
        "OnlineSecurity": "Yes", "OnlineBackup": "Yes", "DeviceProtection": "Yes",
        "TechSupport": "Yes", "StreamingTV": "Yes", "StreamingMovies": "Yes",
        "Contract": "Two year", "PaperlessBilling": "No",
        "PaymentMethod": "Bank transfer (automatic)", "MonthlyCharges": 90.0, "TotalCharges": 6300.0},
}

try:
    for label, body in customers.items():
        req = urllib.request.Request(BASE + "/predict", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=60) as r:
            print(label, "->", json.loads(r.read()))
except urllib.error.URLError as e:
    sys.exit(f"Could not reach {BASE}. Is the API running?  ({e})")
