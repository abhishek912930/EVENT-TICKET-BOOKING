from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.database import Base, engine
from app import models
from app.api import auth, events, bookings
from datetime import datetime, timedelta

Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name, version="1.0.0", description="Event ticket booking API")

app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}

def seed_events():
    from app.database import SessionLocal
    from app.models.event import Event

    db = SessionLocal()
    try:
        if db.query(Event).count() == 0:
            seed = [
                Event(event_code="EVT-CONF-001", name="FutureTech Summit 2027", venue="Bangalore Tech Park", category="conference", starts_at=datetime.utcnow()+timedelta(days=24), ticket_price=1499, seats_available=80),
                Event(event_code="EVT-CONCERT-001", name="Midnight Echo Live", venue="Pune Amphitheatre", category="concert", starts_at=datetime.utcnow()+timedelta(days=18), ticket_price=899, seats_available=120),
                Event(event_code="EVT-SPORT-001", name="City Marathon Challenge", venue="Shivaji Stadium", category="sports", starts_at=datetime.utcnow()+timedelta(days=12), ticket_price=499, seats_available=250),
                Event(event_code="EVT-THEATRE-001", name="The Grand Stage", venue="Royal Theatre", category="theatre", starts_at=datetime.utcnow()+timedelta(days=30), ticket_price=699, seats_available=60),
                Event(event_code="EVT-CONCERT-002", name="Indie Sunset Sessions", venue="Mumbai Waterfront", category="concert", starts_at=datetime.utcnow()+timedelta(days=40), ticket_price=799, seats_available=95),
                Event(event_code="EVT-CONF-002", name="Design & Product Forum", venue="Delhi Convention Centre", category="conference", starts_at=datetime.utcnow()+timedelta(days=35), ticket_price=1299, seats_available=150),
            ]
            db.add_all(seed)
            db.commit()
    finally:
        db.close()


seed_events()
