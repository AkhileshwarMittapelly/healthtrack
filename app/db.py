"""SQLite data layer (stdlib only). Parameterized queries prevent SQL injection."""
import os
import sqlite3
from datetime import datetime, timezone

DB_PATH = os.environ.get(
    "HEALTHTRACK_DB",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "healthtrack.db"),
)
print("Using database:", DB_PATH)
SCHEMA = """
CREATE TABLE IF NOT EXISTS symptom_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id TEXT NOT NULL,
    description TEXT NOT NULL CHECK (length(trim(description)) > 0),
    severity INTEGER NOT NULL CHECK (severity BETWEEN 1 AND 10),
    timestamp TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_patient_ts ON symptom_logs (patient_id, timestamp);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)


def add_log(patient_id: str, description: str, severity: int, timestamp: str | None = None) -> dict:
    ts = timestamp or datetime.now(timezone.utc).isoformat(timespec="microseconds")
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO symptom_logs (patient_id, description, severity, timestamp) VALUES (?, ?, ?, ?)",
            (patient_id, description, severity, ts),
        )
        row = conn.execute("SELECT * FROM symptom_logs WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def get_logs(patient_id: str) -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM symptom_logs WHERE patient_id = ? ORDER BY timestamp ASC, id ASC",
            (patient_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def daily_average(patient_id: str, days: int = 30) -> list[dict]:
    """Average severity per day over the last `days` days (UTC)."""
    with connect() as conn:
        rows = conn.execute(
            """SELECT substr(timestamp, 1, 10) AS day,
                      ROUND(AVG(severity), 2) AS avg_severity,
                      COUNT(*) AS count
               FROM symptom_logs
               WHERE patient_id = ? AND substr(timestamp, 1, 10) >= date('now', ?)
               GROUP BY day ORDER BY day ASC""",
            (patient_id, f"-{days} days"),
        ).fetchall()
    return [dict(r) for r in rows]
