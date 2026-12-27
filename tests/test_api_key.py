from app import models, utils
import hashlib
import secrets


def test_api_key_generation(client):
    client.post(
        "/admins",
        json={
            "email": "admin@example.com",
            "password": "testpassword123",
            "receiver_email": "business@example.com",
        },
    )
    login_response = client.post(
        "/login",
        data={
            "username": "admin@example.com",
            "password": "testpassword123",
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/login/generate", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["api_key"]
    assert "created_at" in response.json()


def test_unauthenticated_api_key_generation(client):
    response = client.get("/login/generate")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


def test_api_key_is_hashed(client, session):
    client.post(
        "/admins",
        json={
            "email": "admin@example.com",
            "password": "testpassword123",
            "receiver_email": "business@example.com",
        },
    )
    login_response = client.post(
        "/login",
        data={
            "username": "admin@example.com",
            "password": "testpassword123",
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/login/generate", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["api_key"]
    assert "created_at" in response.json()


def test_unauthenticated_api_key_generation(client):
    response = client.get("/login/generate")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


def test_api_key_is_hashed(client, session):
    admin_response = client.post(
        "/admins",
        json={
            "email": "admin@example.com",
            "password": "testpassword123",
            "receiver_email": "business@example.com",
        },
    )
    login_response = client.post(
        "/login",
        data={
            "username": "admin@example.com",
            "password": "testpassword123",
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/login/generate", headers={"Authorization": f"Bearer {token}"}
    )
    data = response.json()
    expected_hash = hashlib.sha256(data["api_key"].encode()).hexdigest()

    api_key_record = (
        session.query(models.APIKey)
        .filter(models.APIKey.admin_id == admin_response.json()["id"])
        .first()
    )

    assert api_key_record is not None

    hashed_key = api_key_record.key_hash

    assert response.status_code == 200
    assert hashed_key != data["api_key"]
    assert hashed_key == expected_hash


def test_invalid_api_key(client):
    response = client.post(
        "/message",
        headers={"X-API-key": "invalid_api_key_123"},
        json={
            "sender_email": "customer@example.com",
            "subject": "Test subject",
            "body": "Test message",
        },
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid API-Key."
