from fastapi import APIRouter, Depends
from backend import history_db as db
from backend import auth as auth_service

router = APIRouter(dependencies=[Depends(auth_service.get_current_user)])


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
def alerts(severity: str | None = None, status: str | None = None,
           page: int = 1, per_page: int = 50, limit: int | None = None):
    page = max(1, page)
    if limit is not None:
        per_page = limit
    per_page = min(200, max(1, per_page))
    items, total = db.get_alerts(severity or None, status=status or None,
                                 page=page, per_page=per_page)
    return {"items": items, "total": total, "page": page,
            "pages": max(1, -(-total // per_page)),
            "unread": db.count_unread_alerts()}


@router.patch("/alerts/read-all")  # déclarée avant /alerts/{alert_id}
def read_all_alerts():
    return {"updated": db.mark_all_alerts_read()}


@router.patch("/alerts/{alert_id}")
def read_alert(alert_id: int):
    return {"ok": db.mark_alert_read(alert_id)}
