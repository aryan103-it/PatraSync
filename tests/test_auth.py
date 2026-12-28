def test_login_valid_credentials(client):
    client.post(
        "/admins",
        json={
            "email": "admin@example.com",
            "password": "testpassword123",
            "receiver_email": "business@example.com",
        },
    )

    response = client.post(
        "/login",
        data={
            "username": "admin@example.com",
            "password": "testpassword123",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "Bearer"


def test_valid_password(client):
    client.post(
        "/admins",
        json={
            "email": "admin@example.com",
            "password": "testpassword123",
            "receiver_email": "business@example.com",
        },
    )

    response = client.post(
        "/login",
        data={
            "username": "admin@example.com",
            "password": "wrongpassword123",
        },
    )

    assert response.status_code == 403

    assert response.json()["detail"] == "Invalid email or password."


def test_login_unregistered_email(client):
    response = client.post(
        "/login",
        data={
            "username": "admin@example.com",
            "password": "testpassword123",
        },
    )

    assert response.status_code == 403

    assert response.json()["detail"] == "Invalid email or password."


def test_invalid_jwt(client):
    response = client.get(
        "/login/generate", headers={"Authorization": "Bearer invalid_token_123"}
    )

    assert response.status_code == 401

    assert response.json()["detail"] == "Couldn't validate details."
