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
def ensure_not_started(event: Event) -> None:
    if event.starts_at <= utc_naive(datetime.now(timezone.utc)):
        raise HTTPException(409, "This event has already started")
@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(booking_id: int,
                   user: User = Depends(current_user),
                   db: Session = Depends(get_db)):
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(404, "Booking not found")
    if booking.user_id != user.id:
        raise HTTPException(403, "You can only cancel your own bookings")
    if booking.event.starts_at <= utc_naive(datetime.now(timezone.utc)):
        raise HTTPException(409, "This event has already started")

    # Only a confirmed booking can change, so seats are never returned twice.
    result = db.execute(
        update(Booking)
        .where(Booking.id == booking_id, Booking.status == "confirmed")
        .values(status="cancelled")
    )
    if result.rowcount == 0:
        raise HTTPException(409, "Booking is already cancelled")

    db.execute(
        update(Event)
        .where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + booking.tickets)
    )
    db.commit()
    return booking