
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId

from app.database import get_database
from app.utils.security import get_current_admin


router = APIRouter(
    prefix="/events",
    tags=["Events"]
)


# ---------------- EVENT MODEL ----------------

class EventCreate(BaseModel):
    event_code: str
    name: str
    venue: str
    category: str
    event_date: datetime
    ticket_price: float = Field(gt=0)
    seats_available: int = Field(ge=0)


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

    for event in events:
        event["_id"] = str(event["_id"])

    return events


# ---------------- ADMIN ACCESS ----------------

@router.get("/admin")
def admin_event_access(
    current_admin=Depends(get_current_admin)
):
    return {
        "message": "Admin access granted"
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

    event["_id"] = str(event["_id"])

    return event
