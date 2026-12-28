from fastapi import APIRouter, Depends

from backend import auth as auth_service
from backend import history_db

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(auth_service.require_admin)],
)


@router.post("/reset-data")
def reset_data():
    result = history_db.reset_detections_and_alerts()
    return {"status": "ok", **result}
