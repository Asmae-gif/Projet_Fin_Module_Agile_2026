import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = str(Path(__file__).parent / "data" / "ids.db")


def get_conn():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS detections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        label TEXT NOT NULL,
        attack_type TEXT,
        probability REAL,
        source_file TEXT
    );
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        detection_id INTEGER REFERENCES detections(id),
        severity TEXT NOT NULL,
        date TEXT NOT NULL,
        status TEXT DEFAULT 'new'
    );
    CREATE INDEX IF NOT EXISTS idx_det_date ON detections(date);
    CREATE INDEX IF NOT EXISTS idx_det_type ON detections(attack_type);
    CREATE INDEX IF NOT EXISTS idx_alert_sev ON alerts(severity);
    """)
    conn.commit()
    conn.close()


def severity_from_proba(p):
    if p >= 0.95: return "CRITICAL"
    if p >= 0.85: return "HIGH"
    if p >= 0.70: return "MEDIUM"
    return "LOW"


def insert_detection(label, attack_type, probability, source_file):
    now = datetime.now().isoformat(timespec="seconds")
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO detections(date,label,attack_type,probability,source_file) VALUES(?,?,?,?,?)",
        (now, label, attack_type, probability, source_file))
    det_id = cur.lastrowid
    if label == "ATTACK":
        conn.execute(
            "INSERT INTO alerts(detection_id,severity,date) VALUES(?,?,?)",
            (det_id, severity_from_proba(probability or 0), now))
    conn.commit()
    conn.close()
    return det_id


def get_detections(attack_type=None, label=None, date_from=None, date_to=None, page=1, per_page=20):
    where, params = [], []
    if attack_type: where.append("attack_type = ?"); params.append(attack_type)
    if label:       where.append("label = ?");       params.append(label)
    if date_from:   where.append("date >= ?");       params.append(date_from)
    if date_to:     where.append("date <= ?");       params.append(date_to + "T23:59:59")
    w = ("WHERE " + " AND ".join(where)) if where else ""
    conn = get_conn()
    total = conn.execute(f"SELECT COUNT(*) FROM detections {w}", params).fetchone()[0]
    rows = conn.execute(
        f"SELECT * FROM detections {w} ORDER BY date DESC, id DESC LIMIT ? OFFSET ?",
        params + [per_page, (page - 1) * per_page]).fetchall()
    conn.close()
    return [dict(r) for r in rows], total


def get_stats():
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM detections").fetchone()[0]
    attacks = conn.execute("SELECT COUNT(*) FROM detections WHERE label='ATTACK'").fetchone()[0]
    by_type = conn.execute(
        "SELECT attack_type, COUNT(*) n FROM detections WHERE label='ATTACK' GROUP BY attack_type"
    ).fetchall()
    conn.close()
    return {"total": total, "normal": total - attacks, "attacks": attacks,
            "by_type": {r["attack_type"]: r["n"] for r in by_type}}


def get_alerts(severity=None, limit=50):
    q = ("SELECT a.*, d.attack_type, d.probability, d.source_file "
         "FROM alerts a JOIN detections d ON d.id = a.detection_id")
    params = []
    if severity:
        q += " WHERE a.severity = ?"; params.append(severity)
    q += " ORDER BY a.date DESC, a.id DESC LIMIT ?"; params.append(limit)
    conn = get_conn()
    rows = [dict(r) for r in conn.execute(q, params).fetchall()]
    conn.close()
    return rows


def mark_alert_read(alert_id):
    conn = get_conn()
    conn.execute("UPDATE alerts SET status='read' WHERE id=?", (alert_id,))
    conn.commit()
    conn.close()


def insert_many(rows, source_file):
    """rows = liste de (label, attack_type, probability)"""
    now = datetime.now().isoformat(timespec="seconds")
    conn = get_conn()
    for label, attack_type, proba in rows:
        cur = conn.execute(
            "INSERT INTO detections(date,label,attack_type,probability,source_file) VALUES(?,?,?,?,?)",
            (now, label, attack_type, proba, source_file))
        if label == "ATTACK":
            conn.execute(
                "INSERT INTO alerts(detection_id,severity,date) VALUES(?,?,?)",
                (cur.lastrowid, severity_from_proba(proba or 0), now))
    conn.commit()
    conn.close()