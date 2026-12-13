# Event Ticket Booking System

A full-stack web application for managing events and booking tickets. Users can browse upcoming events, search events, book tickets, and manage their bookings. Administrators can create, update, delete events, and add available seats.

## Tech Stack

**Frontend**
- React.js
- JavaScript
- Tailwind CSS
- Axios

**Backend**
- Python
- FastAPI
- PyMongo
- JWT Authentication
- bcrypt

**Database**
- MongoDB Atlas

**Testing**
- Pytest
- HTTPX

## Features

### User Features
- User registration and login.
- Secure password hashing.
- JWT-based authentication.
- Browse available events.
- Search events by name, venue, and category.
- Book event tickets.
- View personal bookings.
- Cancel bookings before the event starts.
- Automatic seat restoration after cancellation.

### Admin Features
- Admin-only event management.
- Create, update, and delete events.
- Add seats to existing events.
- View event information.

## Project Structure

```text
event-ticket-booking-system/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── events.py
│   │   │   └── bookings.py
│   │   ├── utils/
│   │   │   └── security.py
│   │   ├── database.py
│   │   └── main.py
│   │
│   ├── tests/
│   ├── .env
│   ├── requirements.txt
│   └── pytest.ini
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   └── services/
│   └── package.json
│
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/amit9058807381/event-ticket-booking-system.git
cd event-ticket-booking-system
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file inside the `backend` directory:

```env
MONGODB_URI=your_mongodb_connection_string
JWT_SECRET_KEY=your_secure_random_secret
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

Backend API: http://127.0.0.1:8000

API Documentation: http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

## Running Tests

From the backend directory, activate the virtual environment and run:

```bash
pytest -v
```

## API Overview

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | User login |
| GET | `/events/` | Get all events |
| GET | `/events/search` | Search events |
| POST | `/events/` | Create an event (Admin) |
| PUT | `/events/{event_id}` | Update an event (Admin) |
| DELETE | `/events/{event_id}` | Delete an event (Admin) |
| POST | `/events/{event_id}/add-seats` | Add seats (Admin) |
| POST | `/bookings/` | Book tickets |
| GET | `/bookings/my` | View own bookings |
| DELETE | `/bookings/{booking_id}` | Cancel a booking |

## Security

- Passwords are hashed using bcrypt.
- JWT tokens are used for authentication.
- Protected routes enforce user authentication and admin authorization.
- Sensitive configuration values are stored in environment variables.
- `.env` files are excluded from Git.

## My AI Usage

AI tools, including ChatGPT, were used as development assistance during this project for:
- Understanding project requirements and planning implementation.
- Assistance with backend API development using FastAPI.
- Debugging and resolving errors.
- Writing and improving automated tests.
- Assistance with frontend implementation and integration.
- Reviewing code and improving documentation.

All generated code was reviewed, tested, and integrated into the project by the developer.

## Author

**Amit Pal**

GitHub: https://github.com/amit9058807381

