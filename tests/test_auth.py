"""
Tests d'authentification DeepIDS.
"""
import os
import time

import pytest
from fastapi.testclient import TestClient

# Env vars set in conftest.py before this import.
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


def test_login_valid(client):
    make_user("alice", "Password12345!", is_admin=False)
    r = client.post("/auth/login", json={"username": "alice", "password": "Password12345!"})
    assert r.status_code == 200
    body = r.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"
    assert body["username"] == "alice"
    assert body["is_admin"] is False


def test_login_invalid_password(client):
    make_user("bob", "Password12345!", is_admin=False)
    r = client.post("/auth/login", json={"username": "bob", "password": "wrong-password"})
    assert r.status_code == 401
    assert r.json()["detail"] == "Identifiants invalides."


def test_login_unknown_user_same_message(client):
    r = client.post("/auth/login", json={"username": "nobody_here", "password": "wrong-password"})
    assert r.status_code == 401
    assert r.json()["detail"] == "Identifiants invalides."


def test_protected_endpoint_without_token(client):
    r = client.get("/history")
    assert r.status_code == 401


def test_protected_endpoint_with_valid_token(client):
    make_user("carol", "Password12345!", is_admin=False)
    login = client.post("/auth/login", json={"username": "carol", "password": "Password12345!"})
    token = login.json()["access_token"]
    r = client.get("/history", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    body = r.json()
    assert "items" in body


def test_expired_token_rejected(client):
    make_user("dave", "Password12345!", is_admin=False)
    user = history_db.get_user_by_username("dave")
    # Create an already-expired token manually.
    import jwt
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user["id"]), "iat": int((now - timedelta(hours=2)).timestamp()), "exp": int((now - timedelta(hours=1)).timestamp())}
    token = jwt.encode(payload, os.environ["JWT_SECRET"], algorithm="HS256")
    r = client.get("/history", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


def test_tampered_token_rejected(client):
    make_user("erin", "Password12345!", is_admin=False)
    login = client.post("/auth/login", json={"username": "erin", "password": "Password12345!"})
    token = login.json()["access_token"]
    tampered = token[:-2] + ("A" if token[-1] != "A" else "B")
    r = client.get("/history", headers={"Authorization": f"Bearer {tampered}"})
    assert r.status_code == 401


def test_login_rate_limit(client):
    auth_service.login_limiter.reset()
    # Use a unique IP by going through the limiter directly for determinism.
    ip = "10.10.10.10"
    for _ in range(5):
        auth_service.login_limiter.check(ip)
        auth_service.login_limiter.record_failure(ip)
    with pytest.raises(Exception) as exc:
        auth_service.login_limiter.check(ip)
    assert "429" in str(exc.value) or "Trop" in str(exc.value)
    auth_service.login_limiter.reset()


def test_login_rate_limit_http(client):
    auth_service.login_limiter.reset()
    # 5 failed attempts allowed to be recorded; 6th request should be blocked.
    for i in range(5):
        r = client.post("/auth/login", json={"username": "nosuch", "password": "bad-password"})
        assert r.status_code == 401
    r = client.post("/auth/login", json={"username": "nosuch", "password": "bad-password"})
    assert r.status_code == 429
    auth_service.login_limiter.reset()
