import smtplib
from email.message import EmailMessage
from .config import settings
from pydantic import EmailStr


def smtp(
    receiver_email: EmailStr,
    sender_email: EmailStr,
    subject: str,
    body: str,
):
    message = EmailMessage()

    message["From"] = settings.email
    message["Reply-To"] = sender_email
    message["To"] = receiver_email
    message["Subject"] = subject

    message.set_content(body)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as email_server:
            email_server.login(settings.email, settings.email_password)
            email_server.send_message(message)
    except smtplib.SMTPException:
        raise
    except OSError:
        raise
