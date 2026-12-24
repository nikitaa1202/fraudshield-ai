# FraudShield AI
Demo fraud detection platform built on synthetic (PaySim) data. Not a real banking system.

Status: Week 1 (setup and data exploration).

## Setup (Windows, VS Code terminal)
    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt

## Test
    .venv\Scripts\python -m pytest

## Run the backend
    .venv\Scripts\python -m uvicorn app.main:app --reload --app-dir backend
Open http://127.0.0.1:8000/docs

## Explore the data
Download PaySim from https://www.kaggle.com/datasets/ealaxi/paysim1,
rename the CSV to paysim.csv, put it in ml/data/, then:

    .venv\Scripts\python ml\src\explore.py
