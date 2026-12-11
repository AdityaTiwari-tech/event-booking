from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import admin_user
from app.models import Event
from app.schemas import EventIn, EventOut
from datetime import datetime, timezone
from pydantic import AwareDatetime
from sqlalchemy import func, select
from app.dependencies import admin_user, current_user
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
def utc_naive(value: datetime) -> datetime:
    """Match the format used to store event times."""
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def upcoming_events():
    now = utc_naive(datetime.now(timezone.utc))
    return select(Event).where(Event.starts_at > now).order_by(Event.starts_at)


@router.get("", response_model=list[EventOut],
            dependencies=[Depends(current_user)])
def list_events(db: Session = Depends(get_db)):
    return db.scalars(upcoming_events()).all()


@router.get("/search", response_model=list[EventOut],
            dependencies=[Depends(current_user)])
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: AwareDatetime | None = None,
    date_to: AwareDatetime | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    db: Session = Depends(get_db),
):
    query = upcoming_events()
    if name:
        query = query.where(Event.name.icontains(name, autoescape=True))
    if venue:
        query = query.where(Event.venue.icontains(venue, autoescape=True))
    if category:
        query = query.where(func.lower(Event.category) == category.lower())
    if date_from:
        query = query.where(Event.starts_at >= utc_naive(date_from))
    if date_to:
        query = query.where(Event.starts_at <= utc_naive(date_to))
    if min_price is not None:
        query = query.where(Event.price >= min_price)
    if max_price is not None:
        query = query.where(Event.price <= max_price)
    return db.scalars(query).all()