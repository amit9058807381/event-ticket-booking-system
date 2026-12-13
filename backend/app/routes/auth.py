
from fastapi import APIRouter, HTTPException, status, Form
from pydantic import BaseModel, Field
import bcrypt
from jose import jwt
from datetime import datetime, timedelta, timezone

from app.database import get_database, settings


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

SECRET_KEY = settings.JWT_SECRET_KEY
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str
    password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user: RegisterRequest):
    db = get_database()

    email = user.email.strip().lower()

    existing_user = db.users.find_one({
        "email": email
    })

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    hashed_password = bcrypt.hashpw(
        user.password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    user_data = {
        "name": user.name,
        "email": email,
        "password": hashed_password,
        "role": "user"
    }

    result = db.users.insert_one(user_data)

    return {
        "message": "User registered successfully",
        "id": str(result.inserted_id),
        "name": user.name,
        "email": email
    }


def authenticate_user(email: str, password: str):
    db = get_database()

    email = email.strip().lower()

    existing_user = db.users.find_one({
        "email": email
    })

    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    password_valid = bcrypt.checkpw(
        password.encode("utf-8"),
        existing_user["password"].encode("utf-8")
    )

    if not password_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    expire_time = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    token = jwt.encode(
        {
            "sub": str(existing_user["_id"]),
            "email": existing_user["email"],
            "role": existing_user["role"],
            "exp": expire_time
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@router.post("/login")
def login_user(user: LoginRequest):
    return authenticate_user(
        user.email,
        user.password
    )


@router.post("/token")
def login_swagger(
    username: str = Form(...),
    password: str = Form(...)
):
    return authenticate_user(
        username,
        password
    )
