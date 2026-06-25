import fakeredis
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.services import cache_service as cache_module

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_db(monkeypatch):
    Base.metadata.create_all(bind=engine)
    monkeypatch.setattr(cache_module.cache_service, "_client", fakeredis.FakeRedis(decode_responses=True))
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_register_and_login(client):
    res = client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "name": "Test User", "password": "secret12"},
    )
    assert res.status_code == 200
    assert res.json()["email"] == "test@example.com"

    login = client.post("/api/auth/login", json={"email": "test@example.com", "password": "secret12"})
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_me_requires_auth(client):
    res = client.get("/api/auth/me")
    assert res.status_code == 403
