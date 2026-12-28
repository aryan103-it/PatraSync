  # PatraSync

A backend email-sending API built with **FastAPI** that allows registered admins to receive emails from external applications through secure API keys.

PatraSync provides admin authentication, API key management, email delivery through Gmail SMTP, request validation, rate limiting, and email metadata storage.

## Features

- **Admin registration:** Register admins with an email address, password, and receiver email.
- **Secure authentication:** JWT-based authentication for protected endpoints.
- **Password hashing:** Passwords are hashed using Argon2 before being stored.
- **API key management:** Generate unique API keys for authenticating email requests.
- **Secure API key storage:** API keys are hashed using SHA-256 before being stored in the database.
- **Email delivery:** Send emails through Gmail SMTP over SSL.
- **Rate limiting:** Limit each API key to 10 requests per 60-second window.
- **Email metadata storage:** Store the sender email, subject, admin ID, and creation timestamp.
- **Database migrations:** Manage database schema changes using Alembic.
- **Input validation:** Validate request data using Pydantic.
- **Automated testing:** Test API endpoints and application behavior using pytest.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.14+ | Programming language |
| FastAPI | REST API framework |
| SQLAlchemy | ORM and database interaction |
| PostgreSQL | Main application database |
| Alembic | Database migrations |
| Pydantic Settings | Environment-based configuration |
| PyJWT | JWT authentication |
| pwdlib + Argon2 | Password hashing |
| Gmail SMTP | Email delivery |
| pytest | Automated testing |
| httpx2 | API testing support |
| uv | Dependency and project management |

## How It Works

PatraSync acts as an email-sending service between an external application and an admin's inbox.

1. An admin registers an account with their email, password, and receiver email.
2. The admin logs in and receives a JWT access token.
3. The authenticated admin generates an API key.
4. The external application's backend sends an email request to PatraSync using the API key.
5. PatraSync validates the API key and checks the rate limit.
6. The email is sent to the admin's configured receiver email through Gmail SMTP.
7. Email metadata is stored in the database.

The customer's email address is included as the `Reply-To` address, allowing the admin to reply directly to the original sender.

## Project Structure

```text
PatraSync/
│
├── alembic/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
│
├── app/
│   ├── routers/
│   │   ├── admin.py
│   │   ├── auth.py
│   │   └── email.py
│   │
│   ├── __init__.py
│   ├── api_key.py
│   ├── config.py
│   ├── database.py
│   ├── emails_utility.py
│   ├── main.py
│   ├── models.py
│   ├── oauth2.py
│   ├── rate_limiter.py
│   ├── schemas.py
│   └── utils.py
│
├── tests/
│   ├── conftest.py
│   ├── test_admin.py
│   ├── test_api_key.py
│   ├── test_auth.py
│   ├── test_email.py
│   └── test_rate_limit.py
│
├── .env.example
├── .gitignore
├── alembic.ini
├── LICENSE.md
├── pyproject.toml
└── uv.lock
```

## Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.14 or later
- PostgreSQL
- [uv](https://docs.astral.sh/uv/)

You will also need a Gmail account with an App Password enabled for SMTP authentication.

### 1. Clone the Repository

```bash
git clone https://github.com/aryan103-it/PatraSync.git
```

Navigate into the project directory:

```bash
cd PatraSync
```

### 2. Install Dependencies

Install the project dependencies using uv:

```bash
uv sync
```

### 3. Configure Environment Variables

Create a `.env` file in the project root by copying the example file.

**Linux/macOS:**

```bash
cp .env.example .env
```

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Update the `.env` file with your configuration:

```env
DATABASE_HOSTNAME=localhost
DATABASE_PORT=5432
DATABASE_USERNAME=your_database_username
DATABASE_PASSWORD=your_database_password
DATABASE_NAME=patrasync

SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

EMAIL=your_gmail_address
EMAIL_PASSWORD=your_gmail_app_password
```

**Environment variables:**

| Variable | Description |
|---|---|
| `DATABASE_HOSTNAME` | PostgreSQL server hostname |
| `DATABASE_PORT` | PostgreSQL server port |
| `DATABASE_USERNAME` | PostgreSQL username |
| `DATABASE_PASSWORD` | PostgreSQL password |
| `DATABASE_NAME` | Application database name |
| `SECRET_KEY` | Secret used for signing JWT tokens |
| `ALGORITHM` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT access token expiration time |
| `EMAIL` | Gmail address used to send emails |
| `EMAIL_PASSWORD` | Gmail App Password used for SMTP authentication |

Generate a strong secret key instead of using a placeholder. For example:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**Important:**

- Create the PostgreSQL database specified by `DATABASE_NAME` before running migrations.
- Use a Gmail App Password rather than your regular Gmail password.
- Never commit your `.env` file or expose your credentials.

### 4. Run Database Migrations

Apply the database migrations:

```bash
uv run alembic upgrade head
```

This creates or updates the database tables required by the application.

### 5. Start the Application

Run the FastAPI development server:

```bash
uv run uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### Admin Endpoints

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| POST | `/admins/` | Register a new admin | Not required |

Example request:

```json
{
  "email": "admin@example.com",
  "password": "yourpassword123",
  "receiver_email": "business@example.com"
}
```

### Authentication and API Key Endpoints

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| POST | `/login/` | Authenticate an admin and obtain a JWT token | Not required |
| GET | `/login/generate` | Generate an API key | JWT Bearer token |

The login endpoint accepts form data with `username` (the admin's email) and `password`.

Example successful login response:

```json
{
  "access_token": "your_access_token",
  "token_type": "Bearer"
}
```

Use the returned access token as a Bearer token when generating an API key.

### Email Endpoint

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| POST | `/message/` | Send an email to the admin's configured receiver email | API key |

Example request:

```http
POST /message/
X-API-key: your_api_key
Content-Type: application/json
```

Request body:

```json
{
  "sender_email": "customer@example.com",
  "subject": "Hello",
  "body": "This is a test email."
}
```

Successful response:

```json
"Email sent successfully."
```

The email is sent from the configured Gmail account to the admin's receiver email. The supplied `sender_email` is set as the `Reply-To` address.

## Authentication and Security

PatraSync uses different authentication mechanisms for admin operations and email requests.

### JWT Authentication

- Admins authenticate using their email and password.
- Passwords are hashed using Argon2.
- Successful authentication returns a JWT access token.
- The token contains the admin ID and expiration information.
- Protected admin operations require a valid Bearer token.

### API Key Authentication

- Authenticated admins can generate API keys.
- API keys are generated using Python's `secrets` module.
- Only the SHA-256 hash of each API key is stored in the database.
- Incoming API keys are hashed and compared against stored hashes.
- Invalid API keys are rejected.

The raw API key is returned when generated. Keep it secure because it is used to authorize email requests.

## Rate Limiting

The email endpoint allows a maximum of **10 requests per API key within a 60-second window**.

Requests exceeding this limit receive an HTTP `429 Too Many Requests` response.

The current rate limiter uses in-memory storage. Consequently, its request counts are local to the running application process and are reset when the application restarts. It is not shared across multiple application workers.

## Database Design

PatraSync currently uses three main database models:

### Admins

Stores registered admin information:

- `id`
- `email`
- `password`
- `receiver_email`
- `created_at`

Passwords are stored as Argon2 hashes.

### APIKey

Stores API key information:

- `id`
- `admin_id`
- `key_hash`
- `created_at`

The raw API key is not stored in the database.

### Emails

Stores email metadata:

- `id`
- `admin_id`
- `sender_email`
- `subject`
- `created_at`

**Note:** The email body is intentionally not stored in the database.

## Error Handling

The API uses appropriate HTTP status codes for common errors, including:

| Status Code | Description |
|---|---|
| 401 | Invalid API key |
| 403 | Invalid login credentials |
| 409 | Admin email already registered |
| 422 | Request validation error |
| 429 | Rate limit exceeded |
| 500 | Internal server or metadata storage error |
| 502 | SMTP authentication or service error |
| 503 | Email service temporarily unavailable |

## Running Tests

PatraSync uses pytest and FastAPI's TestClient for automated testing.

Run the test suite:

```bash
uv run pytest -v
```

The tests use an in-memory SQLite database instead of the PostgreSQL database used by the application.

SMTP operations are mocked during testing, so the tests do not send real emails or require Gmail credentials.

The test suite covers:

- Admin registration and validation
- Password hashing
- Admin login and JWT authentication
- API key generation and validation
- API key hashing in the database
- Email endpoint behavior
- Email metadata storage
- SMTP error handling
- Rate limiting

## Future Improvements

Potential improvements for future versions include:

- Persistent, shared rate limiting using Redis.
- API key listing, revocation, and rotation.
- Background email processing.
- Email delivery status tracking and retry handling.
- Deployment and CI/CD automation.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE.md) file for details.

## Author

**aryan103-it**

GitHub: [https://github.com/aryan103-it](https://github.com/aryan103-it) 