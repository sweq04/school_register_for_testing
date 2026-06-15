import pytest
from fastapi import HTTPException
from app.authorization import require_admin, require_teacher_or_admin, check_teacher_has_class_subject
from app.models import User, UserRole, Teacher, ClassSubject
from app.database import SessionLocal, Base, get_engine


@pytest.fixture
def test_db():
    Base.metadata.create_all(bind=get_engine())
    db = SessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=get_engine())


def test_require_admin_with_admin_user():
    admin_user = User(id=1, username="admin", password_hash="hash", role=UserRole.ADMIN)
    require_admin(admin_user)  # Should not raise


def test_require_admin_with_teacher_user():
    teacher_user = User(id=2, username="teacher", password_hash="hash", role=UserRole.TEACHER)
    with pytest.raises(HTTPException) as exc_info:
        require_admin(teacher_user)
    assert exc_info.value.status_code == 403


def test_require_admin_with_parent_user():
    parent_user = User(id=3, username="parent", password_hash="hash", role=UserRole.PARENT)
    with pytest.raises(HTTPException) as exc_info:
        require_admin(parent_user)
    assert exc_info.value.status_code == 403


def test_require_teacher_or_admin_with_admin():
    admin_user = User(id=1, username="admin", password_hash="hash", role=UserRole.ADMIN)
    require_teacher_or_admin(admin_user)  # Should not raise


def test_require_teacher_or_admin_with_teacher():
    teacher_user = User(id=2, username="teacher", password_hash="hash", role=UserRole.TEACHER)
    require_teacher_or_admin(teacher_user)  # Should not raise


def test_require_teacher_or_admin_with_parent():
    parent_user = User(id=3, username="parent", password_hash="hash", role=UserRole.PARENT)
    with pytest.raises(HTTPException) as exc_info:
        require_teacher_or_admin(parent_user)
    assert exc_info.value.status_code == 403
