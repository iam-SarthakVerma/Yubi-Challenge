
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone


DB_PATH = Path(
    os.getenv(
        "VOXGUARD_DB_PATH",
        str(Path(__file__).resolve().parents[2] / "voxguard.db")
    )
)


@contextmanager
def get_connection():
    connection = sqlite3.connect(
        DB_PATH,
        timeout=10.0
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA busy_timeout = 10000")

    try:
        with connection:
            yield connection
    finally:
        connection.close()
def initialize_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with get_connection() as connection:
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("PRAGMA synchronous=NORMAL")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS calls (
                call_id TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                total_violations INTEGER NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def save_call(result: dict):
    created_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO calls (
                call_id,
                status,
                risk_score,
                risk_level,
                total_violations,
                result_json,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(call_id) DO UPDATE SET
                status = excluded.status,
                risk_score = excluded.risk_score,
                risk_level = excluded.risk_level,
                total_violations = excluded.total_violations,
                result_json = excluded.result_json,
                created_at = excluded.created_at
        """, (
            result["call_id"],
            result["status"],
            result["risk_score"],
            result["risk_level"],
            result["total_violations"],
            json.dumps(result),
            created_at,
        ))


def get_call_history(limit: int = 100):
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT call_id, status, risk_score, risk_level,
                   total_violations, created_at
            FROM calls
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [dict(row) for row in rows]


def get_call_by_id(call_id: str):
    with get_connection() as connection:
        row = connection.execute("""
            SELECT result_json, created_at
            FROM calls
            WHERE call_id = ?
        """, (call_id,)).fetchone()

    if row is None:
        return None

    result = json.loads(row["result_json"])
    result["created_at"] = row["created_at"]

    return result
