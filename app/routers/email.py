from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..database import get_db
from .. import schemas, models, api_key, emails_utility, rate_limiter
from ..logging import logger
import smtplib

router = APIRouter(prefix=("/message"), tags=["Message"])


@router.post("/")
def message(
    email: schemas.Email,
    current_api_key: models.APIKey = Depends(api_key.get_current_api_key),
    db: Session = Depends(get_db),
):

    rate_limiter.rate_limit(current_api_key.id)

    current_admin = current_api_key.admin

    try:
        emails_utility.smtp(
            current_admin.receiver_email, email.sender_email, email.subject, email.body
        )

    except smtplib.SMTPAuthenticationError:
        logger.exception("SMTP authentication failed.")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Email service authentication failed.",
        )
    except smtplib.SMTPException:
        logger.exception("SMTP delivery failed.")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Email service is temporarily unavailable.",
        )
    except OSError:
        logger.exception("SMTP connection failed.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email service is temporarily unavailable.",
        )

    new_message = models.Emails(
        admin_id=current_admin.id,
        sender_email=email.sender_email,
        subject=email.subject,
    )

    try:
        db.add(new_message)
        db.commit()
        db.refresh(new_message)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Email was delivered, but failed to save its metadata.",
        )

    return "Email sent successfully."
