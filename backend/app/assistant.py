"""Explains an alert: our guide notes (retrieval) + Gemini (writing)."""
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

from app.retriever import search

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

MODEL = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen")
URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"


class AssistantError(Exception):
    """A problem we can show to the user."""


def warning_signs(alert: dict) -> list[str]:
    """Simple checks worked out by our code, not by the AI."""
    signs = []
    if alert["amount"] > 83:
        signs.append("high amount")
    if alert["hour"] >= 22 or alert["hour"] < 4:
        signs.append("night time payment")
    if alert["category"] in ("shopping_net", "misc_net"):
        signs.append("online purchase")
    elif alert["category"] in ("grocery_pos", "shopping_pos"):
        signs.append("in store purchase")
    return signs


def build_prompt(alert: dict, signs: list[str], notes: list[str]) -> str:
    return (
        "You help a person review a flagged card payment (simulated data).\n"
        "Use only the facts and notes below. Do not invent details and do not "
        "say it is definitely fraud. Write under 120 words in simple English: "
        "why it deserves a check, then what to check.\n\n"
        f"Facts: amount ${alert['amount']}, category {alert['category']}, "
        f"hour {alert['hour']}:00, model score {alert['fraud_score']}.\n"
        f"Warning signs: {', '.join(signs) or 'none of the simple ones'}.\n\n"
        "Notes:\n" + "\n\n".join(notes)
    )


def explain(alert: dict) -> dict:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise AssistantError("GEMINI_API_KEY is missing from the .env file.")

    signs = warning_signs(alert)
    notes = search(" ".join(signs + [alert["category"], "deciding the result"]), top_k=4)
    body = {"contents": [{"parts": [{"text": build_prompt(alert, signs, notes)}]}]}

    try:
        response = httpx.post(URL.format(MODEL), json=body,
                              headers={"x-goog-api-key": key}, timeout=60)
        response.raise_for_status()
        parts = response.json()["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    except httpx.HTTPStatusError as error:
        code = error.response.status_code
        message = error.response.text[:300]
        raise AssistantError(f"Gemini returned error {code}: {message}") from None
    except (httpx.HTTPError, KeyError, IndexError, ValueError):
        raise AssistantError("Could not get an answer from Gemini. Try again.") from None

    return {
        "alert_id": alert["id"],
        "warning_signs": signs,
        "notes_used": [n.splitlines()[0] for n in notes],
        "explanation": text.strip(),
    }
