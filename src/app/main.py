"""FastAPI app. Run from the project root:   uvicorn src.app.main:app"""
from fastapi import FastAPI
from pydantic import BaseModel

from src.serving.inference import get_model, predict_one

app = FastAPI(title="Telco churn prediction API")


class Customer(BaseModel):
    SeniorCitizen: int
    Partner: str
    Dependents: str
    tenure: int
    PhoneService: str
    MultipleLines: str
    InternetService: str
    OnlineSecurity: str
    OnlineBackup: str
    DeviceProtection: str
    TechSupport: str
    StreamingTV: str
    StreamingMovies: str
    Contract: str
    PaperlessBilling: str
    PaymentMethod: str
    MonthlyCharges: float
    TotalCharges: float = 0.0


@app.on_event("startup")
def load_model():
    get_model()          # load once at startup, not on every request


@app.get("/")
def home():
    return {"message": "Churn API is running. Open /docs to try it."}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(c: Customer):
    return predict_one(c.model_dump())
