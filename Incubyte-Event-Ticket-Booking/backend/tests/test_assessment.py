from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

from fastapi import HTTPException

from app.models.user import User
from app.services.booking_service import book_tickets


def create_user(client, email="user@example.com"):
    r = client.post("/api/auth/register", json={"name":"Test User","email":email,"password":"StrongPass123"})
    assert r.status_code == 201
    return r.json()

def token(client, email="user@example.com"):
    r = client.post("/api/auth/login", json={"email":email,"password":"StrongPass123"})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}

def admin_token(client):
    create_user(client, "admin@example.com")
    db = client.db_factory()
    user = db.query(User).filter_by(email="admin@example.com").one()
    user.is_admin = True
    db.commit(); db.close()
    return token(client, "admin@example.com")

def create_event(client, headers, code="EVT-001", seats=5):
    return client.post("/api/events", headers=headers, json={
        "event_code":code,"name":"Python Conference","venue":"Pune Hall","category":"conference",
        "starts_at":(datetime.utcnow()+timedelta(days=20)).isoformat(),
        "ticket_price":500,"seats_available":seats
    })

def test_register_and_login(client):
    create_user(client)
    assert token(client)["Authorization"].startswith("Bearer ")

def test_event_admin_and_duplicate_code(client):
    admin = admin_token(client)
    assert create_event(client, admin).status_code == 201
    assert create_event(client, admin).status_code == 409

def test_booking_reduces_seats_and_cancellation_restores(client):
    admin = admin_token(client)
    event = create_event(client, admin).json()
    create_user(client)
    user = token(client)
    booking = client.post(f"/api/events/{event['id']}/book", headers=user, json={"tickets":2})
    assert booking.status_code == 201
    assert booking.json()["total_price"] == 1000
    assert client.get("/api/events", headers=user).json()[0]["seats_available"] == 3
    cancelled = client.post(f"/api/bookings/{booking.json()['id']}/cancel", headers=user)
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"
    assert client.get("/api/events", headers=user).json()[0]["seats_available"] == 5

def test_overbooking_rejected_without_changing_seats(client):
    admin = admin_token(client)
    event = create_event(client, admin, seats=2).json()
    create_user(client)
    user = token(client)
    response = client.post(f"/api/events/{event['id']}/book", headers=user, json={"tickets":3})
    assert response.status_code == 400
    assert client.get("/api/events", headers=user).json()[0]["seats_available"] == 2

def test_user_cannot_cancel_another_users_booking(client):
    admin = admin_token(client)
    event = create_event(client, admin).json()
    create_user(client)
    user1 = token(client)
    booking = client.post(f"/api/events/{event['id']}/book", headers=user1, json={"tickets":1}).json()
    user2 = token(client, "other@example.com") if False else None
    create_user(client, "other@example.com")
    user2 = token(client, "other@example.com")
    response = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user2)
    assert response.status_code == 403

def test_duplicate_registration_and_invalid_login(client):
    assert create_user(client)["email"] == "user@example.com"
    duplicate = client.post("/api/auth/register", json={"name":"Test User","email":"USER@example.com","password":"StrongPass123"})
    assert duplicate.status_code == 409
    assert client.post("/api/auth/login", json={"email":"user@example.com","password":"wrong-password"}).status_code == 401

def test_profile_logout_detail_and_admin_update(client):
    create_user(client)
    headers = token(client)
    assert client.get("/api/auth/me", headers=headers).status_code == 200
    assert client.post("/api/auth/logout", headers=headers).status_code == 204

    admin = admin_token(client)
    event = create_event(client, admin).json()
    assert client.get(f"/api/events/{event['id']}", headers=headers).status_code == 200
    assert client.put(f"/api/events/{event['id']}", headers=admin, json={"name":"Updated Conference"}).status_code == 200
    assert client.put(f"/api/events/{event['id']}", headers=headers, json={"name":"Hacked"}).status_code == 403

def test_invalid_quantity_double_cancellation_and_past_event(client):
    admin = admin_token(client)
    event = create_event(client, admin, seats=5).json()
    create_user(client)
    headers = token(client)

    for quantity in (0, -1):
        response = client.post(f"/api/events/{event['id']}/book", headers=headers, json={"tickets":quantity})
        assert response.status_code == 422

    booking = client.post(f"/api/events/{event['id']}/book", headers=headers, json={"tickets":1})
    assert booking.status_code == 201
    assert client.post(f"/api/bookings/{booking.json()['id']}/cancel", headers=headers).status_code == 200
    assert client.post(f"/api/bookings/{booking.json()['id']}/cancel", headers=headers).status_code == 400

    past = client.post("/api/events", headers=admin, json={
        "event_code":"PAST-001", "name":"Past Event", "venue":"Hall", "category":"concert",
        "starts_at":"2020-01-01T10:00:00", "ticket_price":100, "seats_available":10
    })
    assert past.status_code == 400

def test_concurrent_booking_prevents_overselling(client, tmp_path):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    engine = create_engine(f"sqlite:///{tmp_path / 'concurrency.db'}", connect_args={"check_same_thread": False})
    Base = __import__("app.database", fromlist=["Base"]).Base
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    session = Session()
    admin = User(name="Race Admin", email="race-admin@example.com", hashed_password="$2b$12$test", is_admin=True)
    race1 = User(name="Race 1", email="race1@example.com", hashed_password="$2b$12$test")
    race2 = User(name="Race 2", email="race2@example.com", hashed_password="$2b$12$test")
    event = __import__("app.models.event", fromlist=["Event"]).Event(
        event_code="RACE-1", name="Race Event", venue="Hall", category="concert",
        starts_at=datetime.utcnow() + timedelta(days=1), ticket_price=100, seats_available=1
    )
    session.add_all([admin, race1, race2, event]); session.commit()
    session.refresh(race1); session.refresh(race2); session.refresh(event)
    user_ids = [race1.id, race2.id]; event_id = event.id
    session.close()

    def attempt(user_id):
        db = Session()
        try:
            book_tickets(db, user_id, event_id, 1)
            return "success"
        except HTTPException:
            db.rollback()
            return "rejected"
        finally:
            db.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, user_ids))

    assert results.count("success") == 1
    assert results.count("rejected") == 1

    db = Session()
    current = db.query(__import__("app.models.event", fromlist=["Event"]).Event).filter_by(id=event_id).one()
    assert current.seats_available == 0
    db.close()

def test_public_list_search_and_detail(client):
    admin = admin_token(client)
    event = create_event(client, admin).json()
    assert client.get("/api/events").status_code == 200
    assert client.get("/api/events/search?q=Python").json()[0]["id"] == event["id"]
    assert client.get(f"/api/events/{event['id']}").status_code == 200

def test_admin_delete_event(client):
    admin = admin_token(client)
    event = create_event(client, admin).json()
    assert client.delete(f"/api/events/{event['id']}", headers=admin).status_code == 204
    assert client.get(f"/api/events/{event['id']}").status_code == 404
