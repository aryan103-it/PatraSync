from unittest.mock import patch
from app import models
from sqlalchemy import inspect
import smtplib


@patch("app.routers.email.emails_utility.smtp")
def test_message_success(mock_smtp, client, authenticated_api_key):

    response = client.post(
        "/message/",
        headers={"X-Api-key": authenticated_api_key},
        json={
            "sender_email": "customer@example.com",
            "subject": "Test subject",
            "body": "This is a test email.",
        },
    )

    assert response.status_code == 200
    assert response.json() == "Email sent successfully."

    mock_smtp.assert_called_once_with(
        "business@example.com",
        "customer@example.com",
        "Test subject",
        "This is a test email.",
    )


@patch("app.routers.email.emails_utility.smtp")
def test_metadata_saved_on_success(mock_smtp, client, session, authenticated_api_key):

    response = client.post(
        "/message/",
        headers={"X-Api-key": authenticated_api_key},
        json={
            "sender_email": "customer@example.com",
            "subject": "Test subject",
            "body": "This is a test email.",
        },
    )
    assert response.status_code == 200

    check_metadata = (
        session.query(models.Emails)
        .filter(models.Emails.sender_email == "customer@example.com")
        .first()
    )

    assert check_metadata is not None
    assert check_metadata.subject == "Test subject"
    assert response.json() == "Email sent successfully."

    mock_smtp.assert_called_once_with(
        "business@example.com",
        "customer@example.com",
        "Test subject",
        "This is a test email.",
    )


@patch("app.routers.email.emails_utility.smtp")
def test_body_not_saved_on_database(mock_smtp, client, session, authenticated_api_key):

    response = client.post(
        "/message/",
        headers={"X-Api-key": authenticated_api_key},
        json={
            "sender_email": "customer@example.com",
            "subject": "Test subject",
            "body": "This is a test email.",
        },
    )
    assert response.status_code == 200

    check_metadata = (
        session.query(models.Emails)
        .filter(models.Emails.sender_email == "customer@example.com")
        .first()
    )

    columns = inspect(models.Emails).columns.keys()

    assert check_metadata is not None
    assert (
        "body" not in columns
    )  # Ensure the body column is not present in the Emails model
    assert response.json() == "Email sent successfully."

    mock_smtp.assert_called_once_with(
        "business@example.com",
        "customer@example.com",
        "Test subject",
        "This is a test email.",
    )


def test_reject_invalid_api_key(client):
    response = client.post("/message/", headers={"X-Api-key": "invalid_api_key"})

    assert response.status_code == 401

    assert response.json() == {"detail": "Invalid API-Key."}


@patch("app.routers.email.emails_utility.smtp")
def test_smtp_failure(mock_smtp, client, authenticated_api_key):
    mock_smtp.side_effect = smtplib.SMTPException("SMTP failed")

    response = client.post(
        "/message/",
        headers={"X-Api-key": authenticated_api_key},
        json={
            "sender_email": "customer@example.com",
            "subject": "Test subject",
            "body": "This is a test email.",
        },
    )

    assert response.status_code == 502
    assert response.json() == {"detail": "Email service is temporarily unavailable."}

    mock_smtp.assert_called_once_with(
        "business@example.com",
        "customer@example.com",
        "Test subject",
        "This is a test email.",
    )


@patch("app.routers.email.emails_utility.smtp")
def test_oserror(mock_smtp, client, authenticated_api_key):
    mock_smtp.side_effect = OSError("OS Error")

    response = client.post(
        "/message/",
        headers={"X-Api-key": authenticated_api_key},
        json={
            "sender_email": "customer@example.com",
            "subject": "Test subject",
            "body": "This is a test email.",
        },
    )

    assert response.status_code == 503
    assert response.json() == {"detail": "Email service is temporarily unavailable."}

    mock_smtp.assert_called_once_with(
        "business@example.com",
        "customer@example.com",
        "Test subject",
        "This is a test email.",
    )

    assert response.status_code == 503
    assert response.json() == {"detail": "Email service is temporarily unavailable."}

    mock_smtp.assert_called_once_with(
        "business@example.com",
        "customer@example.com",
        "Test subject",
        "This is a test email.",
    )
