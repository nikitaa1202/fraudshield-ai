"""Week 2: baseline fraud model using Logistic Regression."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, confusion_matrix,
                             precision_score, recall_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ML_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = ML_DIR / "data" / "fraudTrain.csv"
MODEL_FILE = ML_DIR / "models" / "baseline.joblib"
FEATURES = ["amt", "category", "is_night"]


def load_data() -> pd.DataFrame:
    columns = ["trans_date_trans_time", "category", "amt", "is_fraud"]
    df = pd.read_csv(DATA_FILE, usecols=columns, parse_dates=["trans_date_trans_time"])
    hour = df["trans_date_trans_time"].dt.hour
    df["is_night"] = ((hour >= 22) | (hour < 4)).astype(int)
    return df.sort_values("trans_date_trans_time")  # oldest first


def main() -> None:
    df = load_data()

    # first 80% (older) to learn, last 20% (newer) to check
    cut = int(len(df) * 0.8)
    train, valid = df.iloc[:cut], df.iloc[cut:]

    # scale the amount, turn each category into 0/1 columns
    prepare = ColumnTransformer([
        ("amount", StandardScaler(), ["amt"]),
        ("category", OneHotEncoder(handle_unknown="ignore"), ["category"]),
    ], remainder="passthrough")

    # "balanced" gives the rare fraud cases more importance
    model = Pipeline([
        ("prepare", prepare),
        ("classifier", LogisticRegression(class_weight="balanced", max_iter=1000)),
    ])
    model.fit(train[FEATURES], train["is_fraud"])

    actual = valid["is_fraud"]
    predicted = model.predict(valid[FEATURES])
    probability = model.predict_proba(valid[FEATURES])[:, 1]

    print(f"Training rows: {len(train)}, validation rows: {len(valid)}")
    print(f"Precision: {precision_score(actual, predicted):.3f}")
    print(f"Recall:    {recall_score(actual, predicted):.3f}")
    print(f"PR-AUC:    {average_precision_score(actual, probability):.3f}")
    print("Confusion matrix [[TN FP] [FN TP]]:")
    print(confusion_matrix(actual, predicted))

    MODEL_FILE.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_FILE)
    print(f"Model saved to {MODEL_FILE}")


if __name__ == "__main__":
    main()