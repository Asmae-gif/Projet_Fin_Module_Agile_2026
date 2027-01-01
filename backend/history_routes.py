from fastapi import APIRouter
from backend import history_db as db

router = APIRouter()


@router.get("/history")
def history(attack_type: str | None = None, label: str | None = None,
            date_from: str | None = None, date_to: str | None = None,
            page: int = 1, per_page: int = 20):
    page = max(1, page)
    per_page = min(100, max(1, per_page))
    rows, total = db.get_detections(attack_type or None, label or None,
                                    date_from or None, date_to or None,
                                    page, per_page)
    return {"items": rows, "total": total, "page": page,
            "pages": max(1, -(-total // per_page))}


@router.get("/stats")
def stats():
    return db.get_stats()


@router.get("/summary")  # même contenu que /stats : les bloqueurs de pub bloquent les URL en "/stats?"
def summary():
    return db.get_stats()


@router.get("/statistics")  # alias pour ne rien casser chez l'équipe
def statistics():
    return db.get_stats()


@router.get("/alerts")
def alerts(severity: str | None = None, status: str | None = None, limit: int = 50):
    return {"items": db.get_alerts(severity or None, limit, status or None),
            "unread": db.count_unread_alerts()}


@router.patch("/alerts/read-all")  # déclarée avant /alerts/{alert_id}
def read_all_alerts():
    return {"updated": db.mark_all_alerts_read()}


@router.patch("/alerts/{alert_id}")
def read_alert(alert_id: int):
    return {"ok": db.mark_alert_read(alert_id)}