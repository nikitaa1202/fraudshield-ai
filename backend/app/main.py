from fastapi import FastAPI

app = FastAPI(title="FraudShield AI")


@app.get("/health")
def health() -> dict[str, str]:
    """Simple check that the server is running."""
    return {"status": "ok"}
