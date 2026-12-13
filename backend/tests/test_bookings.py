
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from bson import ObjectId
from datetime import datetime, timedelta, timezone

from app.main import app
from app.utils.security import get_current_user


client = TestClient(app)


def test_create_booking():
    user_id = ObjectId()
    event_id = ObjectId()

    fake_user = {
        "_id": user_id,
        "name": "Test User",
        "email": "test@example.com",
        "role": "user"
    }

    fake_event = {
        "_id": event_id,
        "event_code": "EVT001",
        "name": "Tech Conference",
        "venue": "NIT Raipur",
        "category": "Technology",
        "event_date": datetime.now(timezone.utc) + timedelta(days=10),
        "ticket_price": 500,
        "seats_available": 100
    }

    mock_db = MagicMock()
    mock_db.events.find_one.return_value = fake_event
    mock_db.events.update_one.return_value.modified_count = 1

    app.dependency_overrides[get_current_user] = lambda: fake_user

    try:
        with patch("app.routes.bookings.get_database", return_value=mock_db):
            response = client.post(
                "/bookings/",
                json={
                    "event_id": str(event_id),
                    "tickets": 2
                }
            )

        assert response.status_code == 201
        assert response.json()["message"] == "Booking successful"

    finally:
        app.dependency_overrides.clear()


def test_booking_invalid_event_id():
    fake_user = {
        "_id": ObjectId(),
        "name": "Test User",
        "email": "test@example.com",
        "role": "user"
    }

    app.dependency_overrides[get_current_user] = lambda: fake_user

    try:
        response = client.post(
            "/bookings/",
            json={
                "event_id": "invalid-id",
                "tickets": 2
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid event ID"

    finally:
        app.dependency_overrides.clear()


def test_booking_event_not_found():
    fake_user = {
        "_id": ObjectId(),
        "name": "Test User",
        "email": "test@example.com",
        "role": "user"
    }

    mock_db = MagicMock()
    mock_db.events.find_one.return_value = None

    app.dependency_overrides[get_current_user] = lambda: fake_user

    try:
        with patch("app.routes.bookings.get_database", return_value=mock_db):
            response = client.post(
                "/bookings/",
                json={
                    "event_id": str(ObjectId()),
                    "tickets": 2
                }
            )

        assert response.status_code == 404
        assert response.json()["detail"] == "Event not found"

    finally:
        app.dependency_overrides.clear()


def test_booking_past_event():
    fake_user = {
        "_id": ObjectId(),
        "name": "Test User",
        "email": "test@example.com",
        "role": "user"
    }

    fake_event = {
        "_id": ObjectId(),
        "event_code": "EVT002",
        "name": "Old Tech Conference",
        "venue": "NIT Raipur",
        "category": "Technology",
        "event_date": datetime.now(timezone.utc) - timedelta(days=5),
        "ticket_price": 500,
        "seats_available": 100
    }

    mock_db = MagicMock()
    mock_db.events.find_one.return_value = fake_event

    app.dependency_overrides[get_current_user] = lambda: fake_user

    try:
        with patch("app.routes.bookings.get_database", return_value=mock_db):
            response = client.post(
                "/bookings/",
                json={
                    "event_id": str(fake_event["_id"]),
                    "tickets": 2
                }
            )

        assert response.status_code == 400
        assert response.json()["detail"] == "Cannot book tickets for past events"

    finally:
        app.dependency_overrides.clear()


def test_booking_insufficient_seats():
    fake_user = {
        "_id": ObjectId(),
        "name": "Test User",
        "email": "test@example.com",
        "role": "user"
    }

    event_id = ObjectId()

    fake_event = {
        "_id": event_id,
        "event_code": "EVT003",
        "name": "Tech Conference",
        "venue": "NIT Raipur",
        "category": "Technology",
        "event_date": datetime.now(timezone.utc) + timedelta(days=10),
        "ticket_price": 500,
        "seats_available": 2
    }

    mock_db = MagicMock()
    mock_db.events.find_one.return_value = fake_event

    app.dependency_overrides[get_current_user] = lambda: fake_user

    try:
        with patch("app.routes.bookings.get_database", return_value=mock_db):
            response = client.post(
                "/bookings/",
                json={
                    "event_id": str(event_id),
                    "tickets": 5
                }
            )

        assert response.status_code == 400
        assert response.json()["detail"] == "Not enough seats available"

    finally:
        app.dependency_overrides.clear()


def test_booking_zero_tickets():
    fake_user = {
        "_id": ObjectId(),
        "name": "Test User",
        "email": "test@example.com",
        "role": "user"
    }

    app.dependency_overrides[get_current_user] = lambda: fake_user

    try:
        response = client.post(
            "/bookings/",
            json={
                "event_id": str(ObjectId()),
                "tickets": 0
            }
        )

        assert response.status_code == 422

    finally:
        app.dependency_overrides.clear()


def test_get_my_bookings():
    user_id = ObjectId()

    fake_user = {
        "_id": user_id,
        "name": "Test User",
        "email": "test@example.com",
        "role": "user"
    }

    fake_bookings = [
        {
            "_id": ObjectId(),
            "user_id": user_id,
            "event_id": ObjectId(),
            "event_name": "Tech Conference",
            "tickets": 2,
            "ticket_price": 500,
            "total_price": 1000,
            "status": "confirmed"
        }
    ]

    mock_db = MagicMock()
    mock_db.bookings.find.return_value = fake_bookings

    app.dependency_overrides[get_current_user] = lambda: fake_user

    try:
        with patch("app.routes.bookings.get_database", return_value=mock_db):
            response = client.get("/bookings/my")

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["event_name"] == "Tech Conference"

    finally:
        app.dependency_overrides.clear()


def test_cancel_booking():
    user_id = ObjectId()
    booking_id = ObjectId()
    event_id = ObjectId()

    fake_user = {
        "_id": user_id,
        "name": "Test User",
        "email": "test@example.com",
        "role": "user"
    }

    fake_booking = {
        "_id": booking_id,
        "user_id": user_id,
        "event_id": event_id,
        "event_name": "Tech Conference",
        "tickets": 2,
        "ticket_price": 500,
        "total_price": 1000,
        "status": "confirmed"
    }

    fake_event = {
        "_id": event_id,
        "event_date": datetime.now(timezone.utc) + timedelta(days=10),
        "seats_available": 98
    }

    mock_db = MagicMock()
    mock_db.bookings.find_one.return_value = fake_booking
    mock_db.events.find_one.return_value = fake_event
    mock_db.bookings.update_one.return_value.modified_count = 1

    app.dependency_overrides[get_current_user] = lambda: fake_user

    try:
        with patch("app.routes.bookings.get_database", return_value=mock_db):
            response = client.delete(f"/bookings/{booking_id}")

        assert response.status_code == 200
        assert response.json()["message"] == "Booking cancelled successfully"

    finally:
        app.dependency_overrides.clear()





