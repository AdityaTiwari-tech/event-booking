from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import admin_user
from app.models import Event,Booking
from app.schemas import EventIn, EventOut,SeatsIn
from datetime import datetime, timezone
from pydantic import AwareDatetime
from sqlalchemy import func, select
from app.dependencies import admin_user, current_user
router = APIRouter(prefix="/api/events", tags=["events"])



def commit_event(db: Session) -> None:
    """Save changes, rejecting a duplicate event code."""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Event code already exists")
@router.post("", response_model=EventOut, status_code=201,
             dependencies=[Depends(admin_user)])
def create_event(data: EventIn, db: Session = Depends(get_db)):
    event = Event(**data.model_dump())
    db.add(event)
    commit_event(db)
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
def get_event_or_404(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(404, "Event not found")
    return event


@router.put("/{event_id}", response_model=EventOut,
            dependencies=[Depends(admin_user)])
def update_event(event_id: int, data: EventIn, db: Session = Depends(get_db)):
    event = get_event_or_404(db, event_id)
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    commit_event(db)
    return event


@router.delete("/{event_id}", status_code=204,
               dependencies=[Depends(admin_user)])
def delete_event(event_id: int, db: Session = Depends(get_db)):
    event = get_event_or_404(db, event_id)
    if db.scalar(select(Booking.id).where(Booking.event_id == event.id).limit(1)):
        raise HTTPException(409, "Events with bookings cannot be deleted")
    db.delete(event)
    db.commit()

@router.post("/{event_id}/add-seats", response_model=EventOut,
             dependencies=[Depends(admin_user)])
def add_seats(event_id: int, data: SeatsIn, db: Session = Depends(get_db)):
    event = get_event_or_404(db, event_id)
    # Let the database do the addition so concurrent changes aren't lost.
    event.seats_available = Event.seats_available + data.seats
    db.commit()
    return event