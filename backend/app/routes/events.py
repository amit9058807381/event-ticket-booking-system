
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
import re

from app.database import get_database
from app.utils.security import get_current_admin


router = APIRouter(
    prefix="/events",
    tags=["Events"]
)


# ---------------- EVENT MODELS ----------------

class EventCreate(BaseModel):
    event_code: str
    name: str
    venue: str
    category: str
    event_date: datetime
    ticket_price: float = Field(gt=0)
    seats_available: int = Field(ge=0)


class EventUpdate(BaseModel):
    name: str | None = None
    venue: str | None = None
    category: str | None = None
    event_date: datetime | None = None
    ticket_price: float | None = Field(default=None, gt=0)
    seats_available: int | None = Field(default=None, ge=0)


class AddSeatsRequest(BaseModel):
    seats: int = Field(gt=0)


# ---------------- HELPER FUNCTION ----------------

def serialize_event(event):
    event["_id"] = str(event["_id"])
    return event


# ---------------- CREATE EVENT ----------------

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_event(
    event: EventCreate,
    current_admin=Depends(get_current_admin)
):
    db = get_database()

    existing_event = db.events.find_one({
        "event_code": event.event_code
    })

    if existing_event:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists"
        )

    event_data = event.model_dump()

    result = db.events.insert_one(event_data)

    event_data["_id"] = str(result.inserted_id)

    return {
        "message": "Event created successfully",
        "event_id": str(result.inserted_id),
        "event": event_data
    }


# ---------------- GET ALL EVENTS ----------------

@router.get("/")
def get_events():
    db = get_database()

    events = list(db.events.find())

    return [
        serialize_event(event)
        for event in events
    ]


# ---------------- SEARCH EVENTS ----------------

@router.get("/search")
def search_events(keyword: str):
    db = get_database()

    safe_keyword = re.escape(keyword)

    events = list(
        db.events.find({
            "$or": [
                {
                    "name": {
                        "$regex": safe_keyword,
                        "$options": "i"
                    }
                },
                {
                    "venue": {
                        "$regex": safe_keyword,
                        "$options": "i"
                    }
                },
                {
                    "category": {
                        "$regex": safe_keyword,
                        "$options": "i"
                    }
                }
            ]
        })
    )

    return [
        serialize_event(event)
        for event in events
    ]


# ---------------- ADMIN ACCESS ----------------

@router.get("/admin")
def admin_event_access(
    current_admin=Depends(get_current_admin)
):
    return {
        "message": "Admin access granted"
    }


# ---------------- ADD SEATS ----------------

@router.post("/{event_id}/add-seats")
def add_event_seats(
    event_id: str,
    request: AddSeatsRequest,
    current_admin=Depends(get_current_admin)
):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    db = get_database()

    result = db.events.update_one(
        {"_id": ObjectId(event_id)},
        {
            "$inc": {
                "seats_available": request.seats
            }
        }
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    updated_event = db.events.find_one({
        "_id": ObjectId(event_id)
    })

    return {
        "message": "Seats added successfully",
        "added_seats": request.seats,
        "event": serialize_event(updated_event)
    }


# ---------------- UPDATE EVENT ----------------

@router.put("/{event_id}")
def update_event(
    event_id: str,
    event: EventUpdate,
    current_admin=Depends(get_current_admin)
):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    updates = event.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update"
        )

    db = get_database()

    result = db.events.update_one(
        {"_id": ObjectId(event_id)},
        {"$set": updates}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    updated_event = db.events.find_one({
        "_id": ObjectId(event_id)
    })

    return serialize_event(updated_event)


# ---------------- DELETE EVENT ----------------

@router.delete("/{event_id}")
def delete_event(
    event_id: str,
    current_admin=Depends(get_current_admin)
):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    db = get_database()

    result = db.events.delete_one({
        "_id": ObjectId(event_id)
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    return {
        "message": "Event deleted successfully"
    }


# ---------------- GET EVENT BY ID ----------------

@router.get("/{event_id}")
def get_event_by_id(event_id: str):

    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    db = get_database()

    event = db.events.find_one({
        "_id": ObjectId(event_id)
    })

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    return serialize_event(event)
