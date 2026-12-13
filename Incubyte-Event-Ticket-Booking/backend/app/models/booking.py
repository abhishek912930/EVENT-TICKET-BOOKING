from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("tickets >= 1", name="ck_booking_tickets_positive"),
        CheckConstraint("status IN ('confirmed', 'cancelled')", name="ck_booking_status"),
    )
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    tickets: Mapped[int] = mapped_column(Integer)
    total_price: Mapped[float] = mapped_column(Numeric(10, 2))
    booked_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    status: Mapped[str] = mapped_column(String(20), default="confirmed")
    user = relationship("User", back_populates="bookings")
    event = relationship("Event", back_populates="bookings")

    @property
    def event_name(self):
        return self.event.name if self.event else None

    @property
    def event_venue(self):
        return self.event.venue if self.event else None

    @property
    def event_starts_at(self):
        return self.event.starts_at if self.event else None
