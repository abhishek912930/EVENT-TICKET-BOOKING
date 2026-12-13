from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.event import Event


def utc_naive(value: datetime) -> datetime:
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def book_tickets(db: Session, user_id: int, event_id: int, tickets: int) -> Booking:
    if tickets < 1:
        raise HTTPException(400, "Ticket count must be at least 1")

    event = db.scalar(select(Event).where(Event.id == event_id).with_for_update())
    if not event:
        raise HTTPException(404, "Event not found")
    if utc_naive(event.starts_at) <= datetime.utcnow():
        raise HTTPException(400, "Past or started events cannot be booked")
    if tickets > event.seats_available:
        raise HTTPException(400, "Not enough seats available")

    remaining = event.seats_available - tickets
    changed = db.execute(
        update(Event)
        .where(Event.id == event_id, Event.seats_available >= tickets)
        .values(seats_available=remaining)
    ).rowcount
    if changed != 1:
        db.rollback()
        raise HTTPException(409, "Seat availability changed; please retry")

    unit_price = Decimal(str(event.ticket_price)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total_price = (unit_price * tickets).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    booking = Booking(
        user_id=user_id,
        event_id=event.id,
        tickets=tickets,
        total_price=total_price,
        status="confirmed",
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    event.seats_available = remaining
    return booking


def cancel_booking(db: Session, user_id: int, booking_id: int) -> Booking:
    booking = db.scalar(select(Booking).where(Booking.id == booking_id).with_for_update())
    if not booking:
        raise HTTPException(404, "Booking not found")
    if booking.user_id != user_id:
        raise HTTPException(403, "You can only cancel your own booking")
    if booking.status == "cancelled":
        raise HTTPException(400, "Booking is already cancelled")

    event = db.scalar(select(Event).where(Event.id == booking.event_id).with_for_update())
    if not event:
        raise HTTPException(404, "Event not found")
    if utc_naive(event.starts_at) <= datetime.utcnow():
        raise HTTPException(400, "Booking cannot be cancelled after the event starts")

    booking.status = "cancelled"
    event.seats_available += booking.tickets
    db.commit()
    db.refresh(booking)
    return booking
