from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend import history_db as db

db.init_db()
app = FastAPI(title="Sprint 3 (dev, sans modèle)")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])


@app.get("/history")
def history(attack_type: str | None = None, label: str | None = None,
            date_from: str | None = None, date_to: str | None = None,
            page: int = 1, per_page: int = 20):
    per_page = min(100, max(1, per_page))
    rows, total = db.get_detections(attack_type, label, date_from, date_to, page, per_page)
    return {"items": rows, "total": total, "page": page,
            "pages": max(1, -(-total // per_page))}


@app.get("/stats")
def stats():
    return db.get_stats()


@app.get("/alerts")
def alerts(severity: str | None = None, status: str | None = None,
           page: int = 1, per_page: int = 50):
    per_page = min(200, max(1, per_page))
    items, total = db.get_alerts(severity, status=status, page=page, per_page=per_page)
    return {"items": items, "total": total, "page": page,
            "pages": max(1, -(-total // per_page)),
            "unread": db.count_unread_alerts()}


@app.patch("/alerts/{alert_id}")
def read_alert(alert_id: int):
    return {"ok": db.mark_alert_read(alert_id)}


@app.post("/dev/seed")
def seed():
    n = db.insert_many([("ATTACK", "DoS", 0.97), ("ATTACK", "PortScan", 0.88),
                        ("ATTACK", "DDoS", 0.72), ("NORMAL", None, 0.99)] * 5, "seed.csv")
    return {"inserted": n}