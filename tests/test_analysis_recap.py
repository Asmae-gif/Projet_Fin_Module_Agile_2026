import os
import pytest
from fastapi.testclient import TestClient

from backend.main import app

DATA = os.path.join(os.path.dirname(__file__), "data")


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def post_csv(client, name, headers, **params):
    with open(os.path.join(DATA, name), "rb") as f:
        return client.post(
            "/predict/csv",
            files={"file": (name, f, "text/csv")},
            params=params,
            headers=headers,
        )


def test_csv_recap_present(client, auth_headers):
    r = post_csv(client, "demo_petit.csv", auth_headers)
    assert r.status_code == 200
    d = r.json()
    assert "summary" in d
    assert "max_severity" in d
    s = d["summary"]
    assert s["intrusions_detected"] == d["intrusions_detected"]
    assert s["by_type"] == d["attack_types"]
    assert s["max_severity"] == d["max_severity"]


def test_csv_recap_severity_coherent(client, auth_headers):
    d = post_csv(client, "demo_petit.csv", auth_headers).json()
    if d["intrusions_detected"] == 0:
        assert d["max_severity"] == "NONE"
    else:
        assert d["max_severity"] in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}


def test_csv_recap_mixte(client, auth_headers):
    d = post_csv(client, "demo_mixte_sans_label.csv", auth_headers).json()
    assert d["summary"]["intrusions_detected"] == d["intrusions_detected"]
    assert isinstance(d["summary"]["by_type"], dict)
    # every attack type count should sum to intrusions
    assert sum(d["summary"]["by_type"].values()) == d["intrusions_detected"]
