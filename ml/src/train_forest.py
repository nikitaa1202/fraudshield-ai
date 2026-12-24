"""Week 2: Random Forest, compared fairly with the baseline."""
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, precision_recall_curve
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

# reuse the same data loading and features as the baseline
from train_baseline import FEATURES, ML_DIR, load_data


def main() -> None:
    df = load_data()
    cut = int(len(df) * 0.8)
    train, valid = df.iloc[:cut], df.iloc[cut:]

    # trees don't need scaling; only the category must become numbers
    prepare = ColumnTransformer([
        ("category", OneHotEncoder(handle_unknown="ignore"), ["category"]),
    ], remainder="passthrough")

    model = Pipeline([
        ("prepare", prepare),
        ("classifier", RandomForestClassifier(
            n_estimators=100, max_depth=12, min_samples_leaf=5,
            n_jobs=-1, random_state=42)),
    ])
    print("Training... this may take a few minutes.")
    model.fit(train[FEATURES], train["is_fraud"])

    actual = valid["is_fraud"]
    probability = model.predict_proba(valid[FEATURES])[:, 1]
    print(f"PR-AUC: {average_precision_score(actual, probability):.3f}")

    # check every possible threshold and keep the one with the best F1
    precision, recall, thresholds = precision_recall_curve(actual, probability)
    precision, recall = precision[:-1], recall[:-1]
    f1 = 2 * precision * recall / (precision + recall).clip(1e-12)
    best = f1.argmax()

    flagged = probability >= thresholds[best]
    print(f"\nBest threshold: {thresholds[best]:.3f}")
    print(f"Precision: {precision[best]:.3f}")
    print(f"Recall:    {recall[best]:.3f}")
    print(f"F1:        {f1[best]:.3f}")
    print(f"Alerts:    {flagged.sum()}")

    joblib.dump(model, ML_DIR / "models" / "forest.joblib", compress=3)
    print("\nModel saved as ml/models/forest.joblib")


if __name__ == "__main__":
    main()