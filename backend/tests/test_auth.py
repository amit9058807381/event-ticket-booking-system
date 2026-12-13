from fastapi.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)


def test_register_user():
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"

    response = client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": "Test@12345"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == email
    assert "password" not in data


def test_register_duplicate_email():
    email = f"duplicate_{uuid.uuid4().hex[:8]}@example.com"

    payload = {
        "name": "Test User",
        "email": email,
        "password": "Test@12345"
    }

    first_response = client.post("/auth/register", json=payload)
    second_response = client.post("/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Email already registered"

def test_login_user():
    email = f"login_{uuid.uuid4().hex[:8]}@example.com"

    # First register the user
    client.post(
        "/auth/register",
        json={
            "name": "Login User",
            "email": email,
            "password": "Test@12345"
        }
    )

    # Now login
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "Test@12345"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"
def test_login_invalid_password():
    email = f"wrong_{uuid.uuid4().hex[:8]}@example.com"

    client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": "Test@12345"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "Wrong@12345"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"

def test_login_nonexistent_email():
    response = client.post(
        "/auth/login",
        json={
            "email": f"unknown_{uuid.uuid4().hex[:8]}@example.com",
            "password": "Test@12345"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
def test_login_token_contains_user_data():
    email = f"token_{uuid.uuid4().hex[:8]}@example.com"

    client.post(
        "/auth/register",
        json={
            "name": "Token User",
            "email": email,
            "password": "Test@12345"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "Test@12345"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    from jose import jwt
    from app.routes.auth import SECRET_KEY, ALGORITHM

    payload = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    assert payload["email"] == email
    assert payload["role"] == "user"
    assert "sub" in payload
    assert "exp" in payload    
