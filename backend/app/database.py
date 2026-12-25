"""Saves every checked transaction in a small SQLite database."""
import sqlite3
from contextlib import closing
from pathlib import Path

DB_FILE = Path(__file__).resolve().parents[2] / "fraudshield.db"


def connect() -> sqlite3.Connection:
    """Open the database and create the table if it isn't there yet."""
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row  # lets us read columns by name
    connection.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT DEFAULT (datetime('now', 'localtime')),
            amount REAL,
            category TEXT,
            hour INTEGER,
            fraud_score REAL,
            flagged INTEGER
        )
    """)
    return connection


def save_transaction(amount, category, hour, fraud_score, flagged) -> None:
    with closing(connect()) as connection, connection:
        connection.execute(
            "INSERT INTO transactions (amount, category, hour, fraud_score, flagged) "
            "VALUES (?, ?, ?, ?, ?)",
            (amount, category, hour, fraud_score, flagged),
        )


def get_transactions(limit: int = 50) -> list[dict]:
    """Newest first."""
    with closing(connect()) as connection:
        rows = connection.execute(
            "SELECT * FROM transactions ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]