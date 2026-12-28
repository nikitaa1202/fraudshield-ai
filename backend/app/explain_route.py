"""The API endpoint for the assistant."""
from fastapi import APIRouter, HTTPException

from app.assistant import AssistantError, explain
from app.database import get_alerts

router = APIRouter()


@router.post("/alerts/{alert_id}/explain")
def explain_alert(alert_id: int) -> dict:
    """Ask the assistant to explain one alert."""
    alert = next((a for a in get_alerts() if a["id"] == alert_id), None)
    if alert is None:
        raise HTTPException(404, "No alert with that id.")
    try:
        return explain(alert)
    except AssistantError as error:
        raise HTTPException(503, str(error)) from None
