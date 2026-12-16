"""
history_db.py : persistance SQLite des détections et des alertes (Sprint 3).

Tables :
  - detections(id, date, label, attack_type, probability, source_file)
  - alerts(id, detection_id, severity, date, status)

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


# --------------------------------------------------------------------------
# Connexion
# --------------------------------------------------------------------------
def get_conn():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


@contextmanager
def db():
    """Ouvre une connexion, commit si tout va bien, rollback sinon, ferme toujours."""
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
        CREATE INDEX IF NOT EXISTS idx_det_date  ON detections(date);
        CREATE INDEX IF NOT EXISTS idx_det_type  ON detections(attack_type);
        CREATE INDEX IF NOT EXISTS idx_det_label ON detections(label);
        CREATE INDEX IF NOT EXISTS idx_alert_sev    ON alerts(severity);
        CREATE INDEX IF NOT EXISTS idx_alert_status ON alerts(status);
        """)


# --------------------------------------------------------------------------
# Règles métier
# --------------------------------------------------------------------------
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
    """Uniformise les valeurs avant insertion."""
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


# --------------------------------------------------------------------------
# Écriture
# --------------------------------------------------------------------------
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
    """Insère un flux (et son alerte si ATTACK). Retourne l'id de la détection."""
    with db() as conn:
        return _insert_one(conn, label, attack_type, probability, source_file, _now())


def insert_many(rows, source_file):
    """
    Insère une liste de flux en une seule transaction.
    rows = iterable de (label, attack_type, probability). Retourne le nombre inséré.
    """
    now = _now()
    n = 0
    with db() as conn:
        for label, attack_type, proba in rows:
            _insert_one(conn, label, attack_type, proba, source_file, now)
            n += 1
    return n


# --------------------------------------------------------------------------
# Lecture : historique
# --------------------------------------------------------------------------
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
        # inclut toute la journée de date_to (format AAAA-MM-JJ)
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


# --------------------------------------------------------------------------
# Lecture : statistiques (dashboard)
# --------------------------------------------------------------------------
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

    sev = {s: 0 for s in SEVERITIES}
    sev.update({r["severity"]: r["n"] for r in by_sev})
    return {
        "total": total,
        "normal": total - attacks,
        "attacks": attacks,
        "by_type": {r["t"]: r["n"] for r in by_type},
        "by_severity": sev,
        "unread_alerts": unread,
    }


# --------------------------------------------------------------------------
# Alertes
# --------------------------------------------------------------------------
def get_alerts(severity=None, limit=50, status=None):
    limit = min(500, max(1, int(limit or 50)))
    q = ("SELECT a.*, d.attack_type, d.probability, d.source_file "
         "FROM alerts a JOIN detections d ON d.id = a.detection_id")
    where, params = [], []
    if severity:
        where.append("a.severity = ?")
        params.append(severity.strip().upper())
    if status:
        where.append("a.status = ?")
        params.append(status.strip().lower())
    if where:
        q += " WHERE " + " AND ".join(where)
    q += " ORDER BY a.date DESC, a.id DESC LIMIT ?"
    params.append(limit)

    with db() as conn:
        return [dict(r) for r in conn.execute(q, params).fetchall()]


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