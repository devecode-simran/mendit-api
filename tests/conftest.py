from fastapi.testclient import TestClient
import pytest

from config import settings
from db.session import reset_engine
from main import app
from store import store


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(settings, "database_url", "sqlite:///" + db_path.resolve().as_posix())
    reset_engine()
    store.reset()
    with TestClient(app) as test_client:
        yield test_client
    reset_engine()


@pytest.fixture
def auth_headers(client):
    res = client.post("/api/auth/login", json={"email": "aditi.sharma@email.com", "password": settings.demo_password})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture
def admin_headers(client):
    res = client.post("/api/auth/login", json={"email": "ops@medidash.demo", "password": settings.demo_password})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}
