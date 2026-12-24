"""Final check of the saved model on data it has never seen."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import (average_precision_score, confusion_matrix,
                             f1_score, precision_score, recall_score)

ML_DIR = Path(__file__).resolve().parents[1]
TEST_FILE = ML_DIR / "data" / "fraudTest.csv"
MODEL_FILE = ML_DIR / "models" / "forest.joblib"
FEATURES = ["amt", "category", "is_night"]
THRESHOLD = 0.353  # chosen on validation data; do not change after testing


def main() -> None:
    columns = ["trans_date_trans_time", "category", "amt", "is_fraud"]
    df = pd.read_csv(TEST_FILE, usecols=columns, parse_dates=["trans_date_trans_time"])
    hour = df["trans_date_trans_time"].dt.hour
    df["is_night"] = ((hour >= 22) | (hour < 4)).astype(int)

    model = joblib.load(MODEL_FILE)
    actual = df["is_fraud"]
    probability = model.predict_proba(df[FEATURES])[:, 1]
    flagged = probability >= THRESHOLD

    print(f"Test rows: {len(df)}, fraud cases: {actual.sum()}")
    print(f"PR-AUC:    {average_precision_score(actual, probability):.3f}")
    print(f"Precision: {precision_score(actual, flagged):.3f}")
    print(f"Recall:    {recall_score(actual, flagged):.3f}")
    print(f"F1:        {f1_score(actual, flagged):.3f}")
    print("Confusion matrix [[TN FP] [FN TP]]:")
    print(confusion_matrix(actual, flagged))


if __name__ == "__main__":
    main()