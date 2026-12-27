import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app import rate_limiter
from app.main import app
from app.database import get_db, Base

DATABASE_URL = "sqlite://"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

client = TestClient(app)


@pytest.fixture()
def session():
    Base.metadata.create_all(bind=engine)
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(session):
    def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db
    rate_limiter.requests.clear()
    yield TestClient(app)
    app.dependency_overrides.clear()
    rate_limiter.requests.clear()


@pytest.fixture()
def authenticated_api_key(client):
    client.post(
        "/admins/",
        json={
            "email": "admin@example.com",
            "password": "testpassword123",
            "receiver_email": "business@example.com",
        },
    )

    login_response = client.post(
        "/login", data={"username": "admin@example.com", "password": "testpassword123"}
    )
    token = login_response.json().get("access_token")
    key_response = client.get(
        "/login/generate", headers={"Authorization": f"Bearer {token}"}
    )

    api_key = key_response.json().get("api_key")

    return api_key
