import pytest
from fastapi.testclient import TestClient

from api.app import app


@pytest.fixture
def client():
    return TestClient(app)


def test_real_model_prediction(client):
    assert client.get("/ready").status_code == 200
    response = client.post("/predict", json={"sequence": "ATCG" * 30})
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["confidence"] > 0
    assert payload["predicted_species"] != "Unknown_species"


def test_missing_model_is_unavailable(client, monkeypatch):
    monkeypatch.setattr("api.app.get_classifier", lambda: None)
    assert client.get("/ready").status_code == 503
    assert client.post("/predict", json={"sequence": "ATCG"}).status_code == 503
    assert client.get("/health").status_code == 200


@pytest.mark.parametrize(
    "body,expected_status",
    [
        ({"sequence": " "}, 400),
        ({"sequence": "ATCG", "confidence_threshold": 1.1}, 422),
    ],
)
def test_invalid_requests(client, body, expected_status):
    assert client.post("/predict", json=body).status_code == expected_status
