from fastapi import APIRouter, status, HTTPException, responses, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import schemas, models, utils

router = APIRouter(prefix="/admins", tags=["Admins"])


@router.post(
    "/", status_code=status.HTTP_201_CREATED, response_model=schemas.AdminResponse
)
def create_admin(admin: schemas.AdminCreate, db: Session = Depends(get_db)):
    existing_admin = (
        db.query(models.Admins).filter(models.Admins.email == admin.email).first()
    )
    if existing_admin:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already registered."
        )
    hashed_password = utils.hash(admin.password)
    admin.password = hashed_password
    new_admin = models.Admins(**admin.model_dump())
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return new_admin
