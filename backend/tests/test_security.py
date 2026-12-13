
from bson import ObjectId
from fastapi import HTTPException
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app
from app.utils.security import get_current_user, get_current_admin


client = TestClient(app)


def test_get_current_user_valid_token():
    fake_user = {
        "_id": ObjectId(),
        "name": "Test User",
        "email": "test@example.com",
        "role": "user"
    }

    with patch("app.utils.security.jwt.decode") as mock_decode:
        with patch("app.utils.security.get_database") as mock_db:

            mock_decode.return_value = {
                "sub": str(fake_user["_id"])
            }

            mock_db.return_value.users.find_one.return_value = fake_user

            result = get_current_user(token="valid-token")

            assert result["email"] == "test@example.com"


def test_get_current_user_invalid_token():
    from jose import JWTError

    with patch("app.utils.security.jwt.decode", side_effect=JWTError()):
        try:
            get_current_user(token="invalid-token")
            assert False, "Expected HTTPException"
        except HTTPException as exc:
            assert exc.status_code == 401


def test_get_current_user_nonexistent_user():
    fake_id = str(ObjectId())

    with patch("app.utils.security.jwt.decode") as mock_decode:
        with patch("app.utils.security.get_database") as mock_db:

            mock_decode.return_value = {"sub": fake_id}
            mock_db.return_value.users.find_one.return_value = None

            try:
                get_current_user(token="valid-token")
                assert False, "Expected HTTPException"
            except HTTPException as exc:
                assert exc.status_code == 401


def test_get_current_admin():
    admin_user = {
        "_id": ObjectId(),
        "email": "admin@example.com",
        "role": "admin"
    }

    result = get_current_admin(current_user=admin_user)

    assert result["role"] == "admin"


def test_get_current_admin_forbidden():
    normal_user = {
        "_id": ObjectId(),
        "email": "user@example.com",
        "role": "user"
    }

    try:
        get_current_admin(current_user=normal_user)
        assert False, "Expected HTTPException"
    except HTTPException as exc:
        assert exc.status_code == 403
