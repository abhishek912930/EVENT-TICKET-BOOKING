
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.booking import Booking
from app.models.user import User
from app.schemas.booking import BookRequest, BookingOut
from app.core.security import get_current_user
from app.services.booking_service import book_tickets, cancel_booking

router = APIRouter(prefix="/api", tags=["Bookings"])

@router.post("/events/{event_id}/book", response_model=BookingOut, status_code=201)
def book(event_id: int, payload: BookRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return book_tickets(db, user.id, event_id, payload.tickets)

@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(Booking).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc())).all()

@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel(booking_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return cancel_booking(db, user.id, booking_id)
