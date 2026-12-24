"""Week 1: first look at the Sparkov training data."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save charts to files, no popup window
import matplotlib.pyplot as plt
import pandas as pd

ML_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = ML_DIR / "data" / "fraudTrain.csv"
REPORTS = ML_DIR / "reports"


def main() -> None:
    if not DATA_FILE.exists():
        raise SystemExit(f"Dataset not found: {DATA_FILE}")

    df = pd.read_csv(DATA_FILE)
    df["hour"] = pd.to_datetime(df["trans_date_trans_time"]).dt.hour

    print("Rows, columns:", df.shape)
    print("\nColumns:", list(df.columns))
    print("\nMissing values in total:", df.isna().sum().sum())
    print(f"Fraud rate: {df['is_fraud'].mean():.4%}")

    print("\nAmount by class (0 = legitimate, 1 = fraud):")
    print(df.groupby("is_fraud")["amt"].describe().round(2))

    by_category = df.groupby("category")["is_fraud"].mean().sort_values(ascending=False)
    print("\nFraud rate by category (%):")
    print((by_category * 100).round(2))

    by_hour = df.groupby("hour")["is_fraud"].mean() * 100
    REPORTS.mkdir(exist_ok=True)
    by_hour.plot(kind="bar", title="Fraud rate (%) by hour of day")
    plt.tight_layout()
    plt.savefig(REPORTS / "fraud_by_hour.png")
    print(f"\nChart saved in {REPORTS}")


if __name__ == "__main__":
    main()