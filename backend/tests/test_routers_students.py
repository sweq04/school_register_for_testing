"""
Tests for the students router (CRUD endpoints).

Uses SQLite in-memory with StaticPool — single shared connection so all threads
in the TestClient see the same in-memory database.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_session
from app.models import User, UserRole, Student, Class
from app.auth import hash_password


# ---------------------------------------------------------------------------
# Single-connection SQLite engine shared across all threads
# ---------------------------------------------------------------------------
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


@pytest.fixture(scope="function")
def seeded_client(db_session):
    """Client with admin user + two students pre-seeded."""
    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    test_class = Class(name="Class 3A", year=2026)
    db_session.add(test_class)
    db_session.commit()

    student1 = Student(first_name="John", last_name="Doe", class_id=test_class.id)
    student2 = Student(first_name="Jane", last_name="Smith", class_id=test_class.id)
    db_session.add_all([student1, student2])
    db_session.commit()

    def override_get_session():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as c:
        yield c, db_session, test_class
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def admin_auth():
    return ("admin", "admin123")


def create_admin_and_class(db):
    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    db.add(admin)
    test_class = Class(name="Class 1B", year=2025)
    db.add(test_class)
    db.commit()
    return admin, test_class


def create_non_admin(db):
    user = User(
        username="teacher1",
        password_hash=hash_password("teachpass"),
        role=UserRole.TEACHER,
    )
    db.add(user)
    db.commit()
    return user


# ===========================================================================
# GET /api/students
# ===========================================================================

def test_list_students_returns_all(seeded_client):
    c, _, _ = seeded_client
    response = c.get("/api/students", auth=admin_auth())
    assert response.status_code == 200
    data = response.json()
    assert data["error"] is None
    assert len(data["data"]) == 2


def test_list_students_without_auth(client):
    response = client.get("/api/students")
    assert response.status_code == 401


def test_list_students_empty(client, db_session):
    create_admin_and_class(db_session)
    response = client.get("/api/students", auth=admin_auth())
    assert response.status_code == 200
    assert response.json()["data"] == []


# ===========================================================================
# GET /api/students/{id}
# ===========================================================================

def test_get_student_by_id(seeded_client):
    c, db, _ = seeded_client
    student = db.query(Student).first()
    response = c.get(f"/api/students/{student.id}", auth=admin_auth())
    assert response.status_code == 200
    body = response.json()
    assert body["error"] is None
    assert body["data"]["id"] == student.id
    assert body["data"]["first_name"] == student.first_name


def test_get_student_not_found(seeded_client):
    c, _, _ = seeded_client
    response = c.get("/api/students/99999", auth=admin_auth())
    assert response.status_code == 404


def test_get_student_without_auth(client):
    response = client.get("/api/students/1")
    assert response.status_code == 401


# ===========================================================================
# POST /api/students
# ===========================================================================

def test_create_student_as_admin(client, db_session):
    _, test_class = create_admin_and_class(db_session)
    payload = {"first_name": "Alice", "last_name": "Wonder", "class_id": test_class.id}
    response = client.post("/api/students", json=payload, auth=admin_auth())
    assert response.status_code == 201
    body = response.json()
    assert body["error"] is None
    assert body["data"]["first_name"] == "Alice"
    assert body["data"]["last_name"] == "Wonder"
    assert body["data"]["class_id"] == test_class.id


def test_create_student_as_non_admin(client, db_session):
    _, test_class = create_admin_and_class(db_session)
    create_non_admin(db_session)
    payload = {"first_name": "Bob", "last_name": "Builder", "class_id": test_class.id}
    response = client.post("/api/students", json=payload, auth=("teacher1", "teachpass"))
    assert response.status_code == 403


def test_create_student_without_auth(client):
    response = client.post(
        "/api/students", json={"first_name": "X", "last_name": "Y", "class_id": 1}
    )
    assert response.status_code == 401


def test_create_student_invalid_payload(client, db_session):
    create_admin_and_class(db_session)
    # missing required field: class_id
    response = client.post(
        "/api/students", json={"first_name": "Alice"}, auth=admin_auth()
    )
    assert response.status_code == 422


# ===========================================================================
# PUT /api/students/{id}
# ===========================================================================

def test_update_student_as_admin(seeded_client):
    c, db, _ = seeded_client
    student = db.query(Student).first()
    original_last = student.last_name
    response = c.put(
        f"/api/students/{student.id}",
        json={"first_name": "Updated"},
        auth=admin_auth(),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["first_name"] == "Updated"
    assert body["data"]["last_name"] == original_last


def test_update_student_not_found(seeded_client):
    c, _, _ = seeded_client
    response = c.put("/api/students/99999", json={"first_name": "X"}, auth=admin_auth())
    assert response.status_code == 404


def test_update_student_as_non_admin(seeded_client):
    c, db, _ = seeded_client
    create_non_admin(db)
    student = db.query(Student).first()
    response = c.put(
        f"/api/students/{student.id}",
        json={"first_name": "Hacker"},
        auth=("teacher1", "teachpass"),
    )
    assert response.status_code == 403


# ===========================================================================
# DELETE /api/students/{id}
# ===========================================================================

def test_delete_student_as_admin(seeded_client):
    c, db, _ = seeded_client
    student = db.query(Student).first()
    sid = student.id
    response = c.delete(f"/api/students/{sid}", auth=admin_auth())
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["message"] == "Student deleted successfully"
    db.expire_all()
    assert db.query(Student).filter(Student.id == sid).first() is None


def test_delete_student_not_found(seeded_client):
    c, _, _ = seeded_client
    response = c.delete("/api/students/99999", auth=admin_auth())
    assert response.status_code == 404


def test_delete_student_as_non_admin(seeded_client):
    c, db, _ = seeded_client
    create_non_admin(db)
    student = db.query(Student).first()
    response = c.delete(
        f"/api/students/{student.id}", auth=("teacher1", "teachpass")
    )
    assert response.status_code == 403
