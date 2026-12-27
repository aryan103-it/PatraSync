from unittest.mock import patch


@patch("app.routers.email.emails_utility.smtp")
def test_10_request_per_minute(mock_smtp, client, authenticated_api_key):
    for i in range(10):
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

    assert mock_smtp.call_count == 10


@patch("app.routers.email.emails_utility.smtp")
def test_11th_request_fails(mock_smtp, client, authenticated_api_key):
    for i in range(11):
        response = client.post(
            "/message/",
            headers={"X-Api-key": authenticated_api_key},
            json={
                "sender_email": "customer@example.com",
                "subject": "Test subject",
                "body": "This is a test email.",
            },
        )

    assert response.status_code == 429
    assert (
        response.json()["detail"]
        == "API Request Limit Exceeded, Please Try Again Later "
    )
    assert mock_smtp.call_count == 10


@patch("app.routers.email.emails_utility.smtp")
@patch("app.rate_limiter.time.time")
def test_rate_limit_reset(mock_time, mock_smtp, client, authenticated_api_key):
    mock_time.return_value = 1000
    for i in range(10):
        response = client.post(
            "/message/",
            headers={"X-Api-key": authenticated_api_key},
            json={
                "sender_email": "customer@example.com",
                "subject": "Test subject",
                "body": "This is a test email.",
            },
        )

        assert response.status_code == 200, f"Request {i + 1} failed"
    mock_time.return_value = 1061  # Simulate time after 61 seconds

    response = client.post(
        "/message/",
        headers={"X-Api-key": authenticated_api_key},
        json={
            "sender_email": "customer@example.com",
            "subject": "Test subject",
            "body": "This is a test email.",
        },
    )

    assert response.status_code == 200  # Should succeed after reset

    assert mock_smtp.call_count == 11  # Total calls made to smtp
