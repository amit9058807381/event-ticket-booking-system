from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from bson import ObjectId

from app.main import app
from app.utils.security import get_current_admin


client = TestClient(app)


def test_create_event():
    fake_admin = {
        "_id": ObjectId(),
        "name": "Admin",
        "email": "admin@example.com",
        "role": "admin"
    }

    mock_db = MagicMock()
    mock_db.events.find_one.return_value = None
    mock_db.events.insert_one.return_value.inserted_id = ObjectId()

    app.dependency_overrides[get_current_admin] = lambda: fake_admin

    try:
        with patch("app.routes.events.get_database", return_value=mock_db):

            response = client.post(
                "/events/",
                json={
                    "event_code": "EVT001",
                    "name": "Tech Conference",
                    "venue": "NIT Raipur",
                    "category": "Technology",
                    "event_date": "2027-01-15T10:00:00",
                    "ticket_price": 500,
                    "seats_available": 100
                }
            )

        assert response.status_code == 201

    finally:
        app.dependency_overrides.clear()

def test_create_duplicate_event():
    fake_admin = {
        "_id": ObjectId(),
        "name": "Admin",
        "email": "admin@example.com",
        "role": "admin"
    }

    mock_db = MagicMock()
    mock_db.events.find_one.return_value = {
        "event_code": "EVT001"
    }

    app.dependency_overrides[get_current_admin] = lambda: fake_admin

    try:
        with patch("app.routes.events.get_database", return_value=mock_db):

            response = client.post(
                "/events/",
                json={
                    "event_code": "EVT001",
                    "name": "Tech Conference",
                    "venue": "NIT Raipur",
                    "category": "Technology",
                    "event_date": "2027-01-15T10:00:00",
                    "ticket_price": 500,
                    "seats_available": 100
                }
            )

        assert response.status_code == 409
        assert response.json()["detail"] == "Event code already exists"

    finally:
        app.dependency_overrides.clear()

def test_get_all_events():
    mock_db = MagicMock()

    mock_db.events.find.return_value = [
        {
            "_id": ObjectId(),
            "event_code": "EVT001",
            "name": "Tech Conference",
            "venue": "NIT Raipur",
            "category": "Technology",
            "ticket_price": 500,
            "seats_available": 100
        }
    ]

    with patch("app.routes.events.get_database", return_value=mock_db):
        response = client.get("/events/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Tech Conference"
def test_get_event_by_id():
    event_id = ObjectId()

    fake_event = {
        "_id": event_id,
        "event_code": "EVT001",
        "name": "Tech Conference",
        "venue": "NIT Raipur",
        "category": "Technology",
        "ticket_price": 500,
        "seats_available": 100
    }

    mock_db = MagicMock()
    mock_db.events.find_one.return_value = fake_event

    with patch("app.routes.events.get_database", return_value=mock_db):
        response = client.get(f"/events/{event_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Tech Conference"
    assert response.json()["_id"] == str(event_id)

def test_get_event_not_found():
    event_id = str(ObjectId())

    mock_db = MagicMock()
    mock_db.events.find_one.return_value = None

    with patch("app.routes.events.get_database", return_value=mock_db):
        response = client.get(f"/events/{event_id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"

def test_update_event():
    event_id = ObjectId()

    fake_admin = {
        "_id": ObjectId(),
        "name": "Admin",
        "email": "admin@example.com",
        "role": "admin"
    }

    updated_event = {
        "_id": event_id,
        "event_code": "EVT001",
        "name": "Updated Tech Conference",
        "venue": "NIT Raipur",
        "category": "Technology",
        "ticket_price": 600,
        "seats_available": 100
    }

    mock_db = MagicMock()
    mock_db.events.find_one.return_value = updated_event

    app.dependency_overrides[get_current_admin] = lambda: fake_admin

    try:
        with patch("app.routes.events.get_database", return_value=mock_db):

            response = client.put(
                f"/events/{event_id}",
                json={
                    "name": "Updated Tech Conference",
                    "venue": "NIT Raipur",
                    "category": "Technology",
                    "ticket_price": 600,
                    "seats_available": 100
                }
            )

        assert response.status_code == 200
        assert response.json()["name"] == "Updated Tech Conference"

    finally:
        app.dependency_overrides.clear()


def test_delete_event():
    event_id = ObjectId()

    fake_admin = {
        "_id": ObjectId(),
        "name": "Admin",
        "email": "admin@example.com",
        "role": "admin"
    }

    mock_db = MagicMock()
    mock_db.events.delete_one.return_value.deleted_count = 1

    app.dependency_overrides[get_current_admin] = lambda: fake_admin

    try:
        with patch("app.routes.events.get_database", return_value=mock_db):
            response = client.delete(f"/events/{event_id}")

        assert response.status_code == 200
        assert response.json()["message"] == "Event deleted successfully"

    finally:
        app.dependency_overrides.clear()


def test_search_events():
    mock_db = MagicMock()

    mock_db.events.find.return_value = [
        {
            "_id": ObjectId(),
            "event_code": "EVT001",
            "name": "Tech Conference",
            "venue": "NIT Raipur",
            "category": "Technology",
            "ticket_price": 500,
            "seats_available": 100
        }
    ]

    with patch("app.routes.events.get_database", return_value=mock_db):
        response = client.get("/events/search?keyword=Tech")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Tech Conference"
