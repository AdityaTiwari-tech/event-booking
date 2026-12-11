from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import current_user
from app.models import Booking, Event, User
from app.routers.events import get_event_or_404, utc_naive
from app.schemas import BookingOut, TicketsIn

router = APIRouter(prefix="/api", tags=["bookings"])


@router.post("/events/{event_id}/book", response_model=BookingOut,
             status_code=201)
def book_tickets(event_id: int, data: TicketsIn,
                 user: User = Depends(current_user),
                 db: Session = Depends(get_db)):
    event = get_event_or_404(db, event_id)
    if event.starts_at <= utc_naive(datetime.now(timezone.utc)):
        raise HTTPException(409, "This event has already started")

    # Check and reduce seats in one statement, so we can never oversell.
    result = db.execute(
        update(Event)
        .where(Event.id == event_id, Event.seats_available >= data.tickets)
        .values(seats_available=Event.seats_available - data.tickets)
    )
    if result.rowcount == 0:
        raise HTTPException(409, "Not enough seats available")

    db.refresh(event)
    booking = Booking(user_id=user.id, event=event, tickets=data.tickets,
                      total_price=event.price * data.tickets)
    db.add(booking)
    db.commit()
    return booking


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(current_user),
                db: Session = Depends(get_db)):
    query = (select(Booking).where(Booking.user_id == user.id)
             .order_by(Booking.booked_at.desc()))
    return db.scalars(query).all()