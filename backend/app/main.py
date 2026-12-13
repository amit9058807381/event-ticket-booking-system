
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.auth import router as auth_router
from app.routes.events import router as events_router
from app.routes.bookings import router as bookings_router


app = FastAPI(
    title="Event Ticket Booking System",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)


@app.get("/")
def home():
    return {
        "message": "Event Ticket Booking System API is running"
    }
