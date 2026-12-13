from datetime import datetime
from sqlalchemy import DateTime, Integer, Numeric, String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Event(Base):
    __tablename__ = "events"
    __table_args__ = (CheckConstraint("ticket_price >= 0"), CheckConstraint("seats_available >= 0"))
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    event_code: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(180), index=True)
    venue: Mapped[str] = mapped_column(String(180), index=True)
    category: Mapped[str] = mapped_column(String(80), index=True)
    starts_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    ticket_price: Mapped[float] = mapped_column(Numeric(10, 2))
    seats_available: Mapped[int] = mapped_column(Integer)
    bookings = relationship("Booking", back_populates="event", cascade="all, delete-orphan")
