from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_login_url_endpoint():
    response = client.get("/users/login-url")
    assert response.status_code == 200
    assert "loginUrl" in response.json()


def test_healthcheck():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_profile_requires_authentication():
    response = client.get("/users/profile")
    assert response.status_code == 401
