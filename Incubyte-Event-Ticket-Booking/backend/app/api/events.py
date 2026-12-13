from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.event import Event
from app.models.user import User
from app.schemas.event import EventCreate, EventUpdate, EventOut, AddSeatsRequest
from app.core.security import get_current_user, get_admin_user

router = APIRouter(prefix="/api/events", tags=["Events"])

@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)):
    return db.scalars(select(Event).where(Event.starts_at > datetime.utcnow()).order_by(Event.starts_at)).all()

@router.get("/search", response_model=list[EventOut])
def search_events(q: str | None = None, name: str | None = None, venue: str | None = None, category: str | None = None,
                  start_date: datetime | None = None, end_date: datetime | None = None,
                  date_from: datetime | None = None, date_to: datetime | None = None,
                  min_price: float | None = Query(default=None, ge=0),
                  max_price: float | None = Query(default=None, ge=0),
                  db: Session = Depends(get_db)):
    stmt = select(Event).where(Event.starts_at > datetime.utcnow())
    text_query = q or name
    if text_query:
        stmt = stmt.where(or_(Event.name.ilike(f"%{text_query}%"), Event.event_code.ilike(f"%{text_query}%")))
    if venue:
        stmt = stmt.where(Event.venue.ilike(f"%{venue}%"))
    if category:
        stmt = stmt.where(Event.category.ilike(f"%{category.strip()}%"))
    effective_start = start_date or date_from
    effective_end = end_date or date_to
    if effective_start:
        stmt = stmt.where(Event.starts_at >= utc_naive(effective_start))
    if effective_end:
        stmt = stmt.where(Event.starts_at <= utc_naive(effective_end))
    if effective_start and effective_end and utc_naive(effective_start) > utc_naive(effective_end):
        raise HTTPException(400, "start date cannot be after end date")
    if min_price is not None:
        stmt = stmt.where(Event.ticket_price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Event.ticket_price <= max_price)
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(400, "minimum price cannot exceed maximum price")
    return db.scalars(stmt.order_by(Event.starts_at)).all()

@router.post("", response_model=EventOut, status_code=201)
def create_event(payload: EventCreate, db: Session = Depends(get_db), admin: User = Depends(get_admin_user)):
    if db.scalar(select(Event).where(Event.event_code == payload.event_code)):
        raise HTTPException(409, "Event code already exists")
    starts_at = utc_naive(payload.starts_at)
    if starts_at <= datetime.utcnow():
        raise HTTPException(400, "Event must be in the future")
    event = Event(**payload.model_dump(exclude={"starts_at"}), starts_at=starts_at)
    db.add(event); db.commit(); db.refresh(event)
    return event

@router.put("/{event_id}", response_model=EventOut)
def update_event(event_id: int, payload: EventUpdate, db: Session = Depends(get_db), admin: User = Depends(get_admin_user)):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(404, "Event not found")
    changes = payload.model_dump(exclude_unset=True)
    if "event_code" in changes and db.scalar(select(Event).where(Event.event_code == changes["event_code"], Event.id != event_id)):
        raise HTTPException(409, "Event code already exists")
    if "starts_at" in changes:
        starts_at = utc_naive(changes["starts_at"])
        if starts_at <= datetime.utcnow():
            raise HTTPException(400, "Event must be in the future")
        changes["starts_at"] = starts_at
    for key, value in changes.items():
        setattr(event, key, value)
    db.commit(); db.refresh(event)
    return event

@router.delete("/{event_id}", status_code=204)
def delete_event(event_id: int, db: Session = Depends(get_db), admin: User = Depends(get_admin_user)):
    event = db.get(Event, event_id)
    if not event: raise HTTPException(404, "Event not found")
    db.delete(event); db.commit()

@router.post("/{event_id}/add-seats", response_model=EventOut)
def add_seats(event_id: int, payload: AddSeatsRequest, db: Session = Depends(get_db), admin: User = Depends(get_admin_user)):
    event = db.get(Event, event_id)
    if not event: raise HTTPException(404, "Event not found")
    event.seats_available += payload.seats
    db.commit(); db.refresh(event)
    return event

@router.get("/{event_id}", response_model=EventOut)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(404, "Event not found")
    return event

def utc_naive(value: datetime) -> datetime:
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value
