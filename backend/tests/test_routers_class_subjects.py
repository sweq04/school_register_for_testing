"""
Tests for the class-subjects router.

Uses SQLite in-memory with StaticPool — single shared connection so all threads
in the TestClient see the same in-memory database.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_session
from app.models import User, UserRole, Class, Subject, Teacher, ClassSubject
from app.auth import hash_password


TEST_DATABASE_URL = "sqlite://"  # in-memory


@pytest.fixture(scope="function")
def test_engine():
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(test_engine):
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    db = TestSession()
    yield db
    db.close()


@pytest.fixture(scope="function")
def client(db_session):
    """TestClient with DB dependency overridden to use SQLite session."""
    def override_get_session():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def admin_auth():
    return ("admin", "admin123")


def seed_base_data(db):
    """Create admin user, teacher user+record, class, and subject."""
    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    db.add(admin)

    teacher_user = User(
        username="teacher1",
        password_hash=hash_password("teachpass"),
        role=UserRole.TEACHER,
    )
    db.add(teacher_user)
    db.flush()  # get teacher_user.id before commit

    teacher = Teacher(user_id=teacher_user.id)
    db.add(teacher)

    klass = Class(name="1A", year=2025)
    db.add(klass)

    subject = Subject(name="Mathematics")
    db.add(subject)

    db.commit()
    db.refresh(teacher)
    db.refresh(klass)
    db.refresh(subject)

    return admin, teacher, klass, subject


# ===========================================================================
# GET /api/class-subjects
# ===========================================================================

def test_list_class_subjects_empty(client, db_session):
    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    db_session.commit()

    response = client.get("/api/class-subjects", auth=admin_auth())
    assert response.status_code == 200
    body = response.json()
    assert body["error"] is None
    assert body["data"] == []


def test_list_class_subjects_without_auth(client):
    response = client.get("/api/class-subjects")
    assert response.status_code == 401


# ===========================================================================
# POST /api/class-subjects
# ===========================================================================

def test_create_class_subject_as_admin(client, db_session):
    _, teacher, klass, subject = seed_base_data(db_session)

    payload = {
        "class_id": klass.id,
        "subject_id": subject.id,
        "teacher_id": teacher.id,
    }
    response = client.post("/api/class-subjects", json=payload, auth=admin_auth())
    assert response.status_code == 201
    body = response.json()
    assert body["error"] is None
    assert body["data"]["class_id"] == klass.id
    assert body["data"]["subject_id"] == subject.id
    assert body["data"]["teacher_id"] == teacher.id
    assert "id" in body["data"]


def test_create_class_subject_as_non_admin(client, db_session):
    _, teacher, klass, subject = seed_base_data(db_session)

    payload = {
        "class_id": klass.id,
        "subject_id": subject.id,
        "teacher_id": teacher.id,
    }
    response = client.post(
        "/api/class-subjects", json=payload, auth=("teacher1", "teachpass")
    )
    assert response.status_code == 403


def test_create_class_subject_without_auth(client):
    response = client.post(
        "/api/class-subjects",
        json={"class_id": 1, "subject_id": 1, "teacher_id": 1},
    )
    assert response.status_code == 401


# ===========================================================================
# DELETE /api/class-subjects/{id}
# ===========================================================================

def test_delete_class_subject_as_admin(client, db_session):
    _, teacher, klass, subject = seed_base_data(db_session)

    cs = ClassSubject(class_id=klass.id, subject_id=subject.id, teacher_id=teacher.id)
    db_session.add(cs)
    db_session.commit()
    db_session.refresh(cs)

    response = client.delete(f"/api/class-subjects/{cs.id}", auth=admin_auth())
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["message"] == "Assignment deleted successfully"

    db_session.expire_all()
    assert db_session.query(ClassSubject).filter(ClassSubject.id == cs.id).first() is None


def test_delete_class_subject_not_found(client, db_session):
    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    db_session.commit()

    response = client.delete("/api/class-subjects/99999", auth=admin_auth())
    assert response.status_code == 404


def test_delete_class_subject_as_non_admin(client, db_session):
    _, teacher, klass, subject = seed_base_data(db_session)

    cs = ClassSubject(class_id=klass.id, subject_id=subject.id, teacher_id=teacher.id)
    db_session.add(cs)
    db_session.commit()
    db_session.refresh(cs)

    response = client.delete(
        f"/api/class-subjects/{cs.id}", auth=("teacher1", "teachpass")
    )
    assert response.status_code == 403
