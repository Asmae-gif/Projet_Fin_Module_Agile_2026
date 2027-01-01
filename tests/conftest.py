import os
import tempfile

import pytest

# Ensure test secret is set before backend modules are imported by tests.
os.environ.setdefault("JWT_SECRET", "test-secret-key-for-jwt-32-chars-minimum!!")
os.environ.setdefault("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
os.environ.setdefault("ENV", "dev")

from backend import auth as auth_service
from backend import history_db


TEST_USERNAME = "test_admin"
TEST_PASSWORD = "TestPassword123!"


@pytest.fixture(scope="session", autouse=True)
def isolated_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    original = history_db.DB_PATH
    history_db.DB_PATH = path
    history_db.init_db()
    yield path
    history_db.DB_PATH = original
    try:
        os.remove(path)
    except FileNotFoundError:
        pass


@pytest.fixture(scope="session")
def auth_headers(isolated_db):
    """Fournit un en-tête Authorization Bearer valide (utilisateur admin de test)."""
    history_db.init_db()
    user = history_db.get_user_by_username(TEST_USERNAME)
    if not user:
        pwd_hash = auth_service.hash_password(TEST_PASSWORD)
        history_db.create_user(TEST_USERNAME, pwd_hash, is_admin=True)
        user = history_db.get_user_by_username(TEST_USERNAME)
    token = auth_service.create_access_token(user["id"])
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def auth_user(isolated_db):
    history_db.init_db()
    user = history_db.get_user_by_username(TEST_USERNAME)
    if not user:
        pwd_hash = auth_service.hash_password(TEST_PASSWORD)
        history_db.create_user(TEST_USERNAME, pwd_hash, is_admin=True)
        user = history_db.get_user_by_username(TEST_USERNAME)
    return user
