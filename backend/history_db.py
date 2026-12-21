"""
history_db.py : persistance SQLite des détections, alertes et utilisateurs.

Tables :
  - detections(id, date, label, attack_type, probability, source_file)
  - alerts(id, detection_id, severity, date, status)
  - users(id, username, password_hash, is_admin, created_at)

Règle de sévérité (probabilité d'un flux ATTACK) :
  >= 0.95 CRITICAL | >= 0.85 HIGH | >= 0.70 MEDIUM | sinon LOW
"""
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

DB_PATH = str(Path(__file__).parent / "data" / "ids.db")

SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
UNKNOWN_TYPE = "Unknown"


def get_conn():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


@contextmanager
def db():
    conn = get_conn()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS detections (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT NOT NULL,
            label       TEXT NOT NULL,
            attack_type TEXT,
            probability REAL,
            source_file TEXT
        );
        CREATE TABLE IF NOT EXISTS alerts (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            detection_id INTEGER NOT NULL REFERENCES detections(id) ON DELETE CASCADE,
            severity     TEXT NOT NULL,
            date         TEXT NOT NULL,
            status       TEXT NOT NULL DEFAULT 'new'
        );
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            is_admin      INTEGER NOT NULL DEFAULT 0,
            created_at    TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_det_date  ON detections(date);
        CREATE INDEX IF NOT EXISTS idx_det_type  ON detections(attack_type);
        CREATE INDEX IF NOT EXISTS idx_det_label ON detections(label);
        CREATE INDEX IF NOT EXISTS idx_alert_sev    ON alerts(severity);
        CREATE INDEX IF NOT EXISTS idx_alert_status ON alerts(status);
        CREATE INDEX IF NOT EXISTS idx_users_name   ON users(username);
        """)


def severity_from_proba(p):
    p = p or 0
    if p >= 0.95:
        return "CRITICAL"
    if p >= 0.85:
        return "HIGH"
    if p >= 0.70:
        return "MEDIUM"
    return "LOW"


def _now():
    return datetime.now().isoformat(timespec="seconds")


def _normalize(label, attack_type, probability):
    label = str(label or "").strip().upper()
    if label not in ("NORMAL", "ATTACK"):
        label = "ATTACK" if label and label != "NORMAL" else "NORMAL"
    if label == "NORMAL":
        attack_type = None
    else:
        attack_type = (str(attack_type).strip() if attack_type else "") or UNKNOWN_TYPE
    try:
        probability = float(probability) if probability is not None else None
    except (TypeError, ValueError):
        probability = None
    return label, attack_type, probability


def _insert_one(conn, label, attack_type, probability, source_file, now):
    label, attack_type, probability = _normalize(label, attack_type, probability)
    cur = conn.execute(
        "INSERT INTO detections(date, label, attack_type, probability, source_file) "
        "VALUES (?, ?, ?, ?, ?)",
        (now, label, attack_type, probability, source_file),
    )
    det_id = cur.lastrowid
    if label == "ATTACK":
        conn.execute(
            "INSERT INTO alerts(detection_id, severity, date) VALUES (?, ?, ?)",
            (det_id, severity_from_proba(probability), now),
        )
    return det_id


def insert_detection(label, attack_type, probability, source_file):
    with db() as conn:
        return _insert_one(conn, label, attack_type, probability, source_file, _now())


def insert_many(rows, source_file):
    now = _now()
    n = 0
    with db() as conn:
        for label, attack_type, proba in rows:
            _insert_one(conn, label, attack_type, proba, source_file, now)
            n += 1
    return n


def get_detections(attack_type=None, label=None, date_from=None, date_to=None,
                   page=1, per_page=20):
    page = max(1, int(page or 1))
    per_page = min(100, max(1, int(per_page or 20)))

    where, params = [], []
    if attack_type:
        where.append("attack_type = ? COLLATE NOCASE")
        params.append(attack_type.strip())
    if label:
        where.append("label = ?")
        params.append(label.strip().upper())
    if date_from:
        where.append("date >= ?")
        params.append(date_from)
    if date_to:
        where.append("date <= ?")
        params.append(date_to if "T" in date_to else date_to + "T23:59:59")
    w = ("WHERE " + " AND ".join(where)) if where else ""

    with db() as conn:
        total = conn.execute(f"SELECT COUNT(*) FROM detections {w}", params).fetchone()[0]
        rows = conn.execute(
            f"SELECT * FROM detections {w} ORDER BY date DESC, id DESC LIMIT ? OFFSET ?",
            params + [per_page, (page - 1) * per_page],
        ).fetchall()
    return [dict(r) for r in rows], total


def get_stats():
    with db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM detections").fetchone()[0]
        attacks = conn.execute(
            "SELECT COUNT(*) FROM detections WHERE label = 'ATTACK'").fetchone()[0]
        by_type = conn.execute(
            "SELECT COALESCE(attack_type, ?) AS t, COUNT(*) AS n "
            "FROM detections WHERE label = 'ATTACK' GROUP BY t ORDER BY n DESC",
            (UNKNOWN_TYPE,),
        ).fetchall()
        by_sev = conn.execute(
            "SELECT severity, COUNT(*) AS n FROM alerts GROUP BY severity").fetchall()
        unread = conn.execute(
            "SELECT COUNT(*) FROM alerts WHERE status = 'new'").fetchone()[0]
        recent = conn.execute(
            "SELECT date, source_file, COUNT(*) AS total, "
            "SUM(CASE WHEN label = 'ATTACK' THEN 1 ELSE 0 END) AS attacks "
            "FROM detections GROUP BY date, source_file "
            "ORDER BY date DESC LIMIT 8").fetchall()

    sev = {s: 0 for s in SEVERITIES}
    sev.update({r["severity"]: r["n"] for r in by_sev})
    return {
        "total": total,
        "normal": total - attacks,
        "attacks": attacks,
        "by_type": {r["t"]: r["n"] for r in by_type},
        "by_severity": sev,
        "unread_alerts": unread,
        "recent_analyses": [dict(r) for r in reversed(recent)],
    }


def get_alerts(severity=None, limit=50, status=None, page=1, per_page=None):
    q = ("SELECT a.*, d.attack_type, d.probability, d.source_file "
         "FROM alerts a JOIN detections d ON d.id = a.detection_id")
    count_q = "SELECT COUNT(*) FROM alerts a JOIN detections d ON d.id = a.detection_id"
    where, params = [], []
    if severity:
        where.append("a.severity = ?")
        params.append(severity.strip().upper())
    if status:
        where.append("a.status = ?")
        params.append(status.strip().lower())
    if where:
        clause = " WHERE " + " AND ".join(where)
        q += clause
        count_q += clause

    q += " ORDER BY a.date DESC, a.id DESC LIMIT ? OFFSET ?"
    if per_page is None:
        per_page = limit
    page = max(1, int(page or 1))
    per_page = min(200, max(1, int(per_page or 50)))
    offset = (page - 1) * per_page
    params_with_page = params + [per_page, offset]

    with db() as conn:
        total = conn.execute(count_q, params).fetchone()[0]
        rows = [dict(r) for r in conn.execute(q, params_with_page).fetchall()]
    return rows, total


def count_unread_alerts():
    with db() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM alerts WHERE status = 'new'").fetchone()[0]


def mark_alert_read(alert_id):
    with db() as conn:
        cur = conn.execute("UPDATE alerts SET status = 'read' WHERE id = ?", (alert_id,))
        return cur.rowcount > 0


def mark_all_alerts_read():
    with db() as conn:
        return conn.execute(
            "UPDATE alerts SET status = 'read' WHERE status = 'new'").rowcount


# --- Users ---

def get_user_by_username(username: str):
    with db() as conn:
        row = conn.execute(
            "SELECT id, username, password_hash, is_admin, created_at FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    return dict(row) if row else None


def get_user_by_id(user_id: int):
    with db() as conn:
        row = conn.execute(
            "SELECT id, username, password_hash, is_admin, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    return dict(row) if row else None


def create_user(username: str, password_hash: str, is_admin: bool = False):
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO users(username, password_hash, is_admin, created_at) VALUES (?, ?, ?, ?)",
            (username, password_hash, 1 if is_admin else 0, _now()),
        )
        return cur.lastrowid
def reset_detections_and_alerts():
    """Supprime uniquement les d?tections et alertes. Ne touche jamais aux users."""
    with db() as conn:
        alerts_deleted = conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]
        detections_deleted = conn.execute("SELECT COUNT(*) FROM detections").fetchone()[0]
        conn.execute("DELETE FROM alerts")
        conn.execute("DELETE FROM detections")
        # Reset sqlite sequences for these tables only (if present).
        try:
            conn.execute("DELETE FROM sqlite_sequence WHERE name IN ('alerts', 'detections')")
        except Exception:
            # sqlite_sequence may not exist yet on a fresh DB.
            pass
    return {"deleted_alerts": alerts_deleted, "deleted_detections": detections_deleted}
