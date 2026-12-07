from fastapi import Depends
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from . import models, schemas
from .database import get_db
import hashlib
import secrets

api_key_scheme = APIKeyHeader(name="X-API-Key", auto_error=False)


def create_api_key(admin_id: models.Admins, db: Session):
    key = secrets.token_urlsafe(40)

    key_hash = hashlib.sha256(key.encode()).hexdigest()

    db_key = models.APIKey(admin_id=admin_id, key_hash=key_hash)
    db.add(db_key)
    db.commit()
    db.refresh(db_key)
    return {"api_key": key, "created_at": db_key.created_at}


def get_current_admin(api_key: str = Depends(sch)):
    pass
