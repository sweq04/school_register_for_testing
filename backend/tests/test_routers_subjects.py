"""
Tests for the subjects router (GET /api/subjects, GET /api/subjects/{id}, POST /api/subjects).

Uses SQLite in-memory with StaticPool — single shared connection so all threads
in the TestClient see the same in-memory database.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_session
from app.models import User, UserRole, Subject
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
    """Client with admin user + two subjects pre-seeded."""
    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    db_session.commit()

    subject1 = Subject(name="Mathematics")
    subject2 = Subject(name="Physics")
    db_session.add_all([subject1, subject2])
    db_session.commit()

    def override_get_session():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as c:
        yield c, db_session
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def admin_auth():
    return ("admin", "admin123")


def seed_admin(db):
    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    db.add(admin)
    db.commit()
    return admin


def seed_teacher(db):
    teacher = User(
        username="teacher1",
        password_hash=hash_password("teachpass"),
        role=UserRole.TEACHER,
    )
    db.add(teacher)
    db.commit()
    return teacher


# ===========================================================================
# GET /api/subjects
# ===========================================================================

def test_list_subjects_returns_correct_count(seeded_client):
    """List endpoint returns exactly the number of subjects in the DB."""
    c, _ = seeded_client
    response = c.get("/api/subjects", auth=admin_auth())
    assert response.status_code == 200
    body = response.json()
    assert body["error"] is None
    assert len(body["data"]) == 2


def test_list_subjects_empty(client, db_session):
    """List endpoint returns empty list when no subjects exist."""
    seed_admin(db_session)
    response = client.get("/api/subjects", auth=admin_auth())
    assert response.status_code == 200
    assert response.json()["data"] == []


def test_list_subjects_without_auth(client):
    response = client.get("/api/subjects")
    assert response.status_code == 401


# ===========================================================================
# GET /api/subjects/{id}
# ===========================================================================

def test_get_subject_by_id(seeded_client):
    c, db = seeded_client
    subject = db.query(Subject).first()
    response = c.get(f"/api/subjects/{subject.id}", auth=admin_auth())
    assert response.status_code == 200
    body = response.json()
    assert body["error"] is None
    assert body["data"]["id"] == subject.id
    assert body["data"]["name"] == subject.name


def test_get_subject_not_found(seeded_client):
    c, _ = seeded_client
    response = c.get("/api/subjects/99999", auth=admin_auth())
    assert response.status_code == 404


def test_get_subject_without_auth(client):
    response = client.get("/api/subjects/1")
    assert response.status_code == 401


# ===========================================================================
# POST /api/subjects
# ===========================================================================

def test_create_subject_as_admin(client, db_session):
    seed_admin(db_session)
    payload = {"name": "Chemistry"}
    response = client.post("/api/subjects", json=payload, auth=admin_auth())
    assert response.status_code == 201
    body = response.json()
    assert body["error"] is None
    assert body["data"]["name"] == "Chemistry"
    assert "id" in body["data"]


def test_create_subject_as_non_admin(client, db_session):
    seed_admin(db_session)
    seed_teacher(db_session)
    payload = {"name": "Biology"}
    response = client.post("/api/subjects", json=payload, auth=("teacher1", "teachpass"))
    assert response.status_code == 403


def test_create_subject_without_auth(client):
    response = client.post("/api/subjects", json={"name": "Art"})
    assert response.status_code == 401


def test_create_subject_invalid_payload(client, db_session):
    seed_admin(db_session)
    # name is required
    response = client.post("/api/subjects", json={}, auth=admin_auth())
    assert response.status_code == 422
