from enum import Enum
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.database import (get_alerts, get_transactions, save_transaction,
                          set_alert_status)

app = FastAPI(title="FraudShield AI")

MODEL_FILE = Path(__file__).resolve().parents[2] / "ml" / "models" / "forest.joblib"
THRESHOLD = 0.353  # chosen on validation data

# the merchant categories the model learned from
Category = Enum("Category", {name: name for name in [
    "entertainment", "food_dining", "gas_transport", "grocery_net",
    "grocery_pos", "health_fitness", "home", "kids_pets", "misc_net",
    "misc_pos", "personal_care", "shopping_net", "shopping_pos", "travel",
]}, type=str)


class Status(str, Enum):
    unresolved = "unresolved"
    reviewed = "reviewed"


class Transaction(BaseModel):
    """What the user must send."""
    amount: float = Field(gt=0, description="Amount in US dollars")
    category: Category
    hour: int = Field(ge=0, le=23, description="Hour of day, 0 to 23")


class Prediction(BaseModel):
    """What the API sends back."""
    fraud_score: float
    flagged: bool
    threshold: float


class StatusUpdate(BaseModel):
    status: Status


@lru_cache
def load_model():
    """Load the saved model once and reuse it."""
    if not MODEL_FILE.exists():
        raise HTTPException(503, "Model file not found. Run train_forest.py first.")
    return joblib.load(MODEL_FILE)


@app.get("/health")
def health() -> dict[str, str]:
    """Simple check that the server is running."""
    return {"status": "ok"}


@app.post("/predict")
def predict(transaction: Transaction) -> Prediction:
    """Score one transaction and save it."""
    # same column names and night rule as in training
    row = pd.DataFrame([{
        "amt": transaction.amount,
        "category": transaction.category.value,
        "is_night": int(transaction.hour >= 22 or transaction.hour < 4),
    }])
    score = float(load_model().predict_proba(row)[0, 1])
    flagged = score >= THRESHOLD

    save_transaction(transaction.amount, transaction.category.value,
                     transaction.hour, round(score, 3), flagged)

    return Prediction(fraud_score=round(score, 3), flagged=flagged,
                      threshold=THRESHOLD)


@app.get("/transactions")
def transactions() -> list[dict]:
    """History of checked transactions, newest first."""
    return get_transactions()


@app.get("/alerts")
def alerts() -> list[dict]:
    """Suspicious transactions only."""
    return get_alerts()


@app.patch("/alerts/{alert_id}")
def update_alert(alert_id: int, update: StatusUpdate) -> dict:
    """Mark an alert as reviewed or unresolved."""
    if not set_alert_status(alert_id, update.status.value):
        raise HTTPException(404, "No alert with that id.")
    return {"id": alert_id, "status": update.status.value}
from app.explain_route import router
app.include_router(router)