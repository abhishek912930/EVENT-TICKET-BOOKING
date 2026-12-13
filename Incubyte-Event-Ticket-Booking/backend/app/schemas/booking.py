from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class BookRequest(BaseModel):
    tickets: int = Field(strict=True, ge=1)

class BookingOut(BaseModel):
    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    event_name: str | None = None
    event_venue: str | None = None
    event_starts_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)
