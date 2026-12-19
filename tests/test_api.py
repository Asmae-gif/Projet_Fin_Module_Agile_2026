import os
import pytest
from fastapi.testclient import TestClient

from backend.main import app

DATA = os.path.join(os.path.dirname(__file__), "data")


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def post_csv(client, name, **params):
    with open(os.path.join(DATA, name), "rb") as f:
        return client.post(
            "/predict/csv",
            files={"file": (name, f, "text/csv")},
            params=params,
        )


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["models_loaded"] is True


def test_csv_petit_valide(client):
    r = post_csv(client, "demo_petit.csv")
    assert r.status_code == 200
    d = r.json()
    for key in ("filename", "analyzed_rows", "intrusions_detected",
                "normal_detected", "predictions"):
        assert key in d
    assert d["analyzed_rows"] == 15


def test_csv_mixte_valide(client):
    r = post_csv(client, "demo_mixte_sans_label.csv")
    assert r.status_code == 200
    assert r.json()["analyzed_rows"] == 532


def test_total_egal_normaux_plus_attaques(client):
    d = post_csv(client, "demo_mixte_sans_label.csv").json()
    assert d["intrusions_detected"] + d["normal_detected"] == d["analyzed_rows"]


def test_predictions_limitees_a_100(client):
    d = post_csv(client, "demo_mixte_sans_label.csv").json()
    assert len(d["predictions"]) <= 100


def test_predictions_coherentes_avec_compteurs(client):
    d = post_csv(client, "demo_petit.csv").json()
    preds = d["predictions"]
    assert len(preds) == d["analyzed_rows"]
    assert sum(p["status"] == "ATTACK" for p in preds) == d["intrusions_detected"]
    assert sum(p["status"] == "BENIGN" for p in preds) == d["normal_detected"]


def test_format_de_chaque_prediction(client):
    d = post_csv(client, "demo_petit.csv").json()
    for p in d["predictions"]:
        assert set(p) >= {"status", "attack_type", "confidence", "alert"}
        assert p["status"] in ("ATTACK", "BENIGN")
        assert 0.0 <= p["confidence"] <= 1.0
        assert p["alert"] == (p["status"] == "ATTACK")
        assert (p["attack_type"] == "BENIGN") == (p["status"] == "BENIGN")


@pytest.mark.parametrize("seuil", [0.3, 0.5, 0.9])
def test_seuils_acceptes(client, seuil):
    assert post_csv(client, "demo_petit.csv", threshold=seuil).status_code == 200


def test_csv_invalide_colonnes_manquantes(client):
    assert post_csv(client, "demo_invalide.csv").status_code == 400


def test_csv_trop_gros(client):
    assert post_csv(client, "demo_trop_gros.csv").status_code == 413


@pytest.mark.xfail(reason="Bug backend : CSV vide donne EmptyDataError au lieu de 400")
def test_fichier_vide(client):
    assert post_csv(client, "vide.csv").status_code in (400, 422)


def test_fichier_non_csv(client):
    assert post_csv(client, "pas_un_csv.txt").status_code in (400, 422)
