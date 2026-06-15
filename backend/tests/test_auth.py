import pytest
from fastapi import HTTPException
from app.auth import hash_password, verify_password, get_current_user
from app.models import User, UserRole


def test_hash_password():
    password = "testpass123"
    hashed = hash_password(password)
    assert hashed != password
    assert len(hashed) > 0


def test_verify_password():
    password = "testpass123"
    hashed = hash_password(password)
    assert verify_password(password, hashed) is True
    assert verify_password("wrongpass", hashed) is False


def test_get_current_user_with_valid_credentials(test_db):
    hashed_pw = hash_password("testpass123")
    user = User(username="testuser", password_hash=hashed_pw, role=UserRole.ADMIN)
    test_db.add(user)
    test_db.commit()

    auth_user = get_current_user("testuser", "testpass123", test_db)
    assert auth_user.username == "testuser"
    assert auth_user.role == UserRole.ADMIN


def test_get_current_user_with_invalid_credentials(test_db):
    with pytest.raises(HTTPException) as exc_info:
        get_current_user("invaliduser", "wrongpass", test_db)
    assert exc_info.value.status_code == 401
