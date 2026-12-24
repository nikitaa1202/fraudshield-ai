# FraudShield AI plan (3-4 hours a day)

## Week 1: setup and data exploration
- Day 1: install Python, VS Code, Git; create .venv; run the health test
- Day 2: download PaySim; learn read_csv, shape, dtypes; run explore.py
- Day 3: filtering and groupby; which types contain fraud?
- Day 4: charts for amount and time (`step`)
- Day 5: find leakage columns; write down what you will exclude and why
- Day 6: write findings in docs/notes.md; push to GitHub

## Later weeks
- Week 2: preprocessing, Logistic Regression, Random Forest, precision/recall/PR-AUC
- Week 3: FastAPI prediction endpoints and SQLite
- Week 4: React dashboard
- Week 5: integration, CSV upload, alerts, reports
- Week 6: testing, deployment, README

## Data rules for Week 2
- Do not use `isFlaggedFraud` or the four balance columns. The dataset notes say
  fraud transactions are cancelled, so the balance columns should not be used.
- Do not feed `nameOrig` / `nameDest` IDs to the model.
- Split by time (`step`): train on earlier, validate and test on later transactions.
- Scores may be lower without the balance columns. Report them honestly.
