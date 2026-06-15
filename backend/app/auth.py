import hashlib
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy.orm import Session
from app.database import get_session
from app.models import User

security = HTTPBasic()


def hash_password(password: str) -> str:
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against its SHA-256 hash."""
    return hash_password(plain_password) == hashed_password


def get_current_user(username: str, password: str, db: Session) -> User:
    """Authenticate user with username and password, raise 401 on failure."""
    user = db.query(User).filter(User.username == username).first()

    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )

    return user


def get_current_user_dependency(
    credentials: HTTPBasicCredentials = Depends(security),
    db: Session = Depends(get_session),
) -> User:
    """FastAPI dependency: extract and validate current user from HTTP Basic Auth."""
    return get_current_user(credentials.username, credentials.password, db)
