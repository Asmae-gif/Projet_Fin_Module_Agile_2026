"""
Tests pour les correctifs: pagination alertes et format date/historique.
"""
import os
import sqlite3
import tempfile

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend import auth as auth_service
from backend import history_db


@pytest.fixture()
def temp_db(monkeypatch):
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    monkeypatch.setattr(history_db, "DB_PATH", path)
    history_db.init_db()
    yield path
    try:
        os.remove(path)
    except FileNotFoundError:
        pass


@pytest.fixture()
def headers(temp_db):
    pwd = auth_service.hash_password("TestPassword123!")
    uid = history_db.create_user("tester", pwd, is_admin=False)
    token = auth_service.create_access_token(uid)
    return {"Authorization": f"Bearer {token}"}


def seed_alerts(n=25):
    rows = [("ATTACK", f"T{i%3}", 0.9) for i in range(n)]
    history_db.insert_many(rows, "test.csv")


def test_get_alerts_pagination(temp_db):
    seed_alerts(25)
    items, total = history_db.get_alerts(page=1, per_page=10)
    assert total == 25
    assert len(items) == 10
    items2, total2 = history_db.get_alerts(page=3, per_page=10)
    assert total2 == 25
    assert len(items2) == 5
    ids1 = {i["id"] for i in items}
    ids2 = {i["id"] for i in items2}
    assert ids1.isdisjoint(ids2)


def test_get_alerts_filter_status(temp_db):
    seed_alerts(5)
    items, total = history_db.get_alerts(status="new", page=1, per_page=50)
    assert total == 5
    # mark one read
    history_db.mark_alert_read(items[0]["id"])
    items_new, total_new = history_db.get_alerts(status="new", page=1, per_page=50)
    items_read, total_read = history_db.get_alerts(status="read", page=1, per_page=50)
    assert total_new == 4
    assert total_read == 1


def test_alerts_endpoint_shape(temp_db, headers):
    # build a tiny app with the real router
    from backend.history_routes import router
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    # seed
    seed_alerts(12)
    r = client.get("/alerts", params={"page": 1, "per_page": 5}, headers=headers)
    assert r.status_code == 200
    body = r.json()
    assert set(body.keys()) == {"items", "total", "page", "pages", "unread"}
    assert body["total"] == 12
    assert body["page"] == 1
    assert body["pages"] == 3
    assert len(body["items"]) == 5
    assert body["unread"] == 12


def test_history_date_not_truncated_in_storage(temp_db):
    # insert and verify stored date is full ISO seconds
    history_db.insert_many([("NORMAL", None, 0.1)], "f.csv")
    rows, total = history_db.get_detections()
    assert total == 1
    d = rows[0]["date"]
    # format YYYY-MM-DDTHH:MM:SS
    assert len(d) == 19
    assert d[4] == "-" and d[7] == "-" and d[10] == "T" and d[13] == ":" and d[16] == ":"
