from fastapi.testclient import TestClient
from app.main import app


def test_reference_app_smoke():
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    data = client.get("/alerts").json()
    assert data["count"] >= 1
