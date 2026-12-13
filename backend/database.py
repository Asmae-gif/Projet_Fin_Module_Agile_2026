import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "ids_logs.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL,
                attack_type TEXT NOT NULL,
                confidence REAL NOT NULL,
                alert INTEGER NOT NULL
            )
            """
        )


def log_prediction(res: dict):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO predictions (created_at, status, attack_type, confidence, alert) VALUES (?, ?, ?, ?, ?)",
            (
                datetime.now(timezone.utc).isoformat(),
                res["status"],
                res["attack_type"],
                res["confidence"],
                int(res["alert"]),
            ),
        )


def fetch_history(limit: int = 50, alerts_only: bool = False) -> list[dict]:
    query = "SELECT id, created_at, status, attack_type, confidence, alert FROM predictions"
    if alerts_only:
        query += " WHERE alert = 1"
    query += " ORDER BY id DESC LIMIT ?"
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(query, (limit,)).fetchall()
    return [
        {
            "id": r["id"],
            "created_at": r["created_at"],
            "status": r["status"],
            "attack_type": r["attack_type"],
            "confidence": r["confidence"],
            "alert": bool(r["alert"]),
        }
        for r in rows
    ]


def fetch_statistics() -> dict:
    with sqlite3.connect(DB_PATH) as conn:
        total = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
        attacks = conn.execute("SELECT COUNT(*) FROM predictions WHERE alert = 1").fetchone()[0]
        normal = total - attacks
        dist_rows = conn.execute(
            "SELECT attack_type, COUNT(*) FROM predictions WHERE alert = 1 GROUP BY attack_type ORDER BY COUNT(*) DESC"
        ).fetchall()
    return {
        "total_flows": total,
        "normal_flows": normal,
        "intrusions": attacks,
        "attack_types_count": 14,
        "distribution": {row[0]: row[1] for row in dist_rows},
    }