"""Saves every checked transaction in a small SQLite database."""
import sqlite3
from contextlib import closing
from pathlib import Path

DB_FILE = Path(__file__).resolve().parents[2] / "fraudshield.db"


def connect() -> sqlite3.Connection:
    """Open the database and make sure the table is up to date."""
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
    # add the new "status" column without losing saved rows
    columns = [row["name"] for row in connection.execute("PRAGMA table_info(transactions)")]
    if "status" not in columns:
        connection.execute(
            "ALTER TABLE transactions ADD COLUMN status TEXT DEFAULT 'unresolved'")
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


def get_alerts() -> list[dict]:
    """Only the flagged transactions, newest first."""
    with closing(connect()) as connection:
        rows = connection.execute(
            "SELECT * FROM transactions WHERE flagged = 1 ORDER BY id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def set_alert_status(alert_id: int, status: str) -> bool:
    """Change an alert's status. Returns False if there is no such alert."""
    with closing(connect()) as connection, connection:
        cursor = connection.execute(
            "UPDATE transactions SET status = ? WHERE id = ? AND flagged = 1",
            (status, alert_id),
        )
    return cursor.rowcount == 1