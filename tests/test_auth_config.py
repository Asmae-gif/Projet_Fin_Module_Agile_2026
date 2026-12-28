"""
Vérifie que le serveur refuse de démarrer sans JWT_SECRET valide.
"""
import importlib
import os

import pytest


def _reload_main(monkeypatch, secret):
    # isolate env
    if secret is None:
        monkeypatch.delenv("JWT_SECRET", raising=False)
    else:
        monkeypatch.setenv("JWT_SECRET", secret)
    # reload auth module config check via validate_security_config
    from backend import auth as auth_service
    return auth_service


def test_missing_jwt_secret_raises(monkeypatch):
    auth_service = _reload_main(monkeypatch, None)
    with pytest.raises(RuntimeError):
        auth_service.validate_security_config()


def test_short_jwt_secret_raises(monkeypatch):
    auth_service = _reload_main(monkeypatch, "short-secret")
    with pytest.raises(RuntimeError):
        auth_service.validate_security_config()


def test_valid_jwt_secret_ok(monkeypatch):
    auth_service = _reload_main(monkeypatch, "a" * 32)
    auth_service.validate_security_config()
