from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session
from . import models, schemas
from .database import get_db
import hashlib
import secrets


def create_api_key(admin_id: models.Admins, db: Session):
    key = secrets.token_urlsafe(40)

    key_hash = hashlib.sha256(key.encode()).hexdigest()

    db_key = models.APIKey(admin_id=admin_id, key_hash=key_hash)
    db.add(db_key)
    db.commit()
    db.refresh(db_key)
    return {"api_key": key, "created_at": db_key.created_at}


def get_current_admin(
    api_key: str = Header(..., alias="X-API-key"), db: Session = Depends(get_db)
):

    key_hash = hashlib.sha256(api_key.encode()).hexdigest()

    api_key_record = (
        db.query(models.APIKey).filter(models.APIKey.key_hash == key_hash).first()
    )

    if not api_key_record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API-Key."
        )

    admin = (
        db.query(models.Admins)
        .filter(models.Admins.id == api_key_record.admin_id)
        .first()
    )

    # admin = api_key_record

    return admin


def get_current_api_key(
    api_key: str = Header(..., alias="X-API-key"), db: Session = Depends(get_db)
):
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()

    api_key_record = (
        db.query(models.APIKey).filter(models.APIKey.key_hash == key_hash).first()
    )

    if not api_key_record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API-Key."
        )

    return api_key_record
