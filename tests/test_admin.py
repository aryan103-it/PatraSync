from app import models, utils


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome To Patrasync(EmailSending)-API"}


def test_create_admin(client):
    response = client.post(
        "/admins",
        json={
            "email": "admin@example.com",
            "password": "testpassword123",
            "receiver_email": "business@example.com",
        },
    )

    assert response.status_code == 201
    data = response.json()

    assert data["email"] == "admin@example.com"
    assert data["receiver_email"] == "business@example.com"
    assert "password" not in data
    assert "id" in data


def test_password_is_hashed(client, session):
    response = client.post(
        "/admins",
        json={
            "email": "admin@example.com",
            "password": "testpassword123",
            "receiver_email": "business@example.com",
        },
    )
    assert response.status_code == 201

    admin = (
        session.query(models.Admins)
        .filter(models.Admins.email == "admin@example.com")
        .first()
    )

    assert admin is not None
    assert admin.password != "testpassword123"
    assert utils.verify_password("testpassword123", admin.password)


def test_create_admin_invalid_email(client):
    response = client.post(
        "/admins",
        json={
            "email": "invalid-email",
            "password": "testpassword123",
            "receiver_email": "business@example.com",
        },
    )

    assert response.status_code == 422


def test_create_admin_missing_field(client):
    response = client.post(
        "/admins",
        json={
            "email": "admin@example.com",
            "password": "testpassword123",
            "receiver_email": "",
        },
    )

    assert response.status_code == 422


def test_duplicate_emails(client):
    admin_data = {
        "email": "admin@example.com",
        "password": "testpassword123",
        "receiver_email": "business@example.com",
    }

    first_response = client.post("/admins", json=admin_data)
    second_response = client.post("/admins", json=admin_data)

    assert first_response.status_code == 201
    assert second_response.status_code == 409

    assert second_response.json()["detail"] == "Email already registered."
