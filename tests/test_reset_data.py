"""
Tests remise à zéro des données (admin only).
"""
import os

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend import auth as auth_service
from backend import history_db


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


def make_user(username, password, is_admin=False):
    existing = history_db.get_user_by_username(username)
    if existing:
        return existing
    pwd_hash = auth_service.hash_password(password)
    uid = history_db.create_user(username, pwd_hash, is_admin=is_admin)
    return history_db.get_user_by_id(uid)


def token_for(username, password, is_admin):
    make_user(username, password, is_admin=is_admin)
    user = history_db.get_user_by_username(username)
    return auth_service.create_access_token(user["id"])


def seed_data():
    history_db.insert_many([
        ("ATTACK", "DoS", 0.97),
        ("NORMAL", None, 0.1),
        ("ATTACK", "DDoS", 0.88),
    ], "seed.csv")


def test_reset_requires_auth(client):
    r = client.post("/admin/reset-data")
    assert r.status_code == 401


def test_reset_forbidden_for_non_admin(client):
    token = token_for("analyst1", "Password12345!", is_admin=False)
    r = client.post("/admin/reset-data", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


def test_reset_admin_ok_and_users_intact(client):
    # ensure there is data
    seed_data()
    det_before, total_before = history_db.get_detections()
    assert total_before > 0

    # create admin and a normal user that must survive
    admin_token = token_for("adminreset", "Password12345!", is_admin=True)
    make_user("survivor", "Password12345!", is_admin=False)
    users_before = {u["username"] for u in _list_users_direct()}

    r = client.post("/admin/reset-data", headers={"Authorization": f"Bearer {admin_token}"})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["deleted_detections"] >= 1
    assert body["deleted_alerts"] >= 1

    # detections/alerts emptied
    rows, total = history_db.get_detections()
    assert total == 0
    assert rows == []
    alerts, alerts_total = history_db.get_alerts(page=1, per_page=50)
    assert alerts_total == 0
    assert alerts == []

    # users table intact
    users_after = {u["username"] for u in _list_users_direct()}
    assert users_before.issubset(users_after)
    assert "survivor" in users_after
    assert "adminreset" in users_after


def _list_users_direct():
    with history_db.db() as conn:
        rows = conn.execute("SELECT id, username, is_admin FROM users ORDER BY id").fetchall()
    return [dict(r) for r in rows]
