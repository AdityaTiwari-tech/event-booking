from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import admin_user
from app.models import Event
from app.schemas import EventIn, EventOut

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=EventOut, status_code=201,
             dependencies=[Depends(admin_user)])
def create_event(data: EventIn, db: Session = Depends(get_db)):
    event = Event(**data.model_dump())
    db.add(event)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Event code already exists")
    return event