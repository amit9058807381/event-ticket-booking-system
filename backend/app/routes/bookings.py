
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from bson import ObjectId
from datetime import datetime, timezone

from app.database import get_database
from app.utils.security import get_current_user


router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"]
)


# ---------------- BOOKING MODEL ----------------

class BookingCreate(BaseModel):
    event_id: str
    tickets: int = Field(ge=1)


# ---------------- CREATE BOOKING ----------------

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_booking(
    booking: BookingCreate,
    current_user=Depends(get_current_user)
):
    if not ObjectId.is_valid(booking.event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID"
        )

    db = get_database()

    event = db.events.find_one({
        "_id": ObjectId(booking.event_id)
    })

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    now = datetime.now(timezone.utc)
    event_date = event["event_date"]

    if event_date.tzinfo is None:
        event_date = event_date.replace(tzinfo=timezone.utc)

    if event_date <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot book tickets for past events"
        )

    if booking.tickets > event["seats_available"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough seats available"
        )

    update_result = db.events.update_one(
        {
            "_id": ObjectId(booking.event_id),
            "seats_available": {"$gte": booking.tickets}
        },
        {
            "$inc": {"seats_available": -booking.tickets}
        }
    )

    if update_result.modified_count == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough seats available"
        )

    total_price = event["ticket_price"] * booking.tickets

    booking_data = {
        "user_id": current_user["_id"],
        "event_id": ObjectId(booking.event_id),
        "event_name": event["name"],
        "tickets": booking.tickets,
        "ticket_price": event["ticket_price"],
        "total_price": total_price,
        "booking_date": now,
        "status": "confirmed"
    }

    result = db.bookings.insert_one(booking_data)

    return {
        "message": "Booking successful",
        "booking_id": str(result.inserted_id),
        "event_name": event["name"],
        "tickets": booking.tickets,
        "total_price": total_price,
        "status": "confirmed"
    }


# ---------------- GET MY BOOKINGS ----------------

@router.get("/my")
def get_my_bookings(
    current_user=Depends(get_current_user)
):
    db = get_database()

    bookings = list(
        db.bookings.find({
            "user_id": current_user["_id"]
        })
    )

    for booking in bookings:
        booking["_id"] = str(booking["_id"])
        booking["user_id"] = str(booking["user_id"])
        booking["event_id"] = str(booking["event_id"])

    return bookings


# ---------------- CANCEL BOOKING ----------------

@router.delete("/{booking_id}")
def cancel_booking(
    booking_id: str,
    current_user=Depends(get_current_user)
):
    if not ObjectId.is_valid(booking_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid booking ID"
        )

    db = get_database()

    booking = db.bookings.find_one({
        "_id": ObjectId(booking_id),
        "user_id": current_user["_id"]
    })

    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )

    if booking["status"] == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking already cancelled"
        )

    event = db.events.find_one({
        "_id": booking["event_id"]
    })

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    now = datetime.now(timezone.utc)
    event_date = event["event_date"]

    if event_date.tzinfo is None:
        event_date = event_date.replace(tzinfo=timezone.utc)

    if event_date <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel booking after event has started"
        )

    result = db.bookings.update_one(
        {
            "_id": ObjectId(booking_id),
            "user_id": current_user["_id"],
            "status": "confirmed"
        },
        {
            "$set": {
                "status": "cancelled",
                "cancelled_at": now
            }
        }
    )

    if result.modified_count == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking could not be cancelled"
        )

    db.events.update_one(
        {"_id": booking["event_id"]},
        {
            "$inc": {
                "seats_available": booking["tickets"]
            }
        }
    )

    return {
        "message": "Booking cancelled successfully"
    }
