"""
Tests for the classes router (CRUD endpoints).

Uses SQLite in-memory with StaticPool — single shared connection so all threads
in the TestClient see the same in-memory database.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_session
from app.models import User, UserRole, Class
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
    """Client with admin user + two classes pre-seeded."""
    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    class1 = Class(name="Class 1A", year=2025)
    class2 = Class(name="Class 2B", year=2026)
    db_session.add_all([class1, class2])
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


def create_admin(db):
    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    db.add(admin)
    db.commit()
    return admin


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
# GET /api/classes
# ===========================================================================

def test_list_classes_returns_correct_count(seeded_client):
    c, _ = seeded_client
    response = c.get("/api/classes", auth=admin_auth())
    assert response.status_code == 200
    data = response.json()
    assert data["error"] is None
    assert len(data["data"]) == 2


def test_list_classes_without_auth(client):
    response = client.get("/api/classes")
    assert response.status_code == 401


def test_list_classes_empty(client, db_session):
    create_admin(db_session)
    response = client.get("/api/classes", auth=admin_auth())
    assert response.status_code == 200
    assert response.json()["data"] == []


# ===========================================================================
# GET /api/classes/{id}
# ===========================================================================

def test_get_class_by_id(seeded_client):
    c, db = seeded_client
    class_obj = db.query(Class).first()
    response = c.get(f"/api/classes/{class_obj.id}", auth=admin_auth())
    assert response.status_code == 200
    body = response.json()
    assert body["error"] is None
    assert body["data"]["id"] == class_obj.id
    assert body["data"]["name"] == class_obj.name
    assert body["data"]["year"] == class_obj.year


def test_get_class_not_found(seeded_client):
    c, _ = seeded_client
    response = c.get("/api/classes/99999", auth=admin_auth())
    assert response.status_code == 404


def test_get_class_without_auth(client):
    response = client.get("/api/classes/1")
    assert response.status_code == 401


# ===========================================================================
# POST /api/classes
# ===========================================================================

def test_create_class_as_admin_returns_201_with_correct_data(client, db_session):
    create_admin(db_session)
    payload = {"name": "Class 3C", "year": 2027}
    response = client.post("/api/classes", json=payload, auth=admin_auth())
    assert response.status_code == 201
    body = response.json()
    assert body["error"] is None
    assert body["data"]["name"] == "Class 3C"
    assert body["data"]["year"] == 2027
    assert "id" in body["data"]


def test_create_class_as_non_admin(client, db_session):
    create_admin(db_session)
    create_non_admin(db_session)
    payload = {"name": "Class 4D", "year": 2028}
    response = client.post("/api/classes", json=payload, auth=("teacher1", "teachpass"))
    assert response.status_code == 403


def test_create_class_without_auth(client):
    response = client.post("/api/classes", json={"name": "X", "year": 2025})
    assert response.status_code == 401


def test_create_class_invalid_payload(client, db_session):
    create_admin(db_session)
    # missing required field: year
    response = client.post("/api/classes", json={"name": "Class A"}, auth=admin_auth())
    assert response.status_code == 422


# ===========================================================================
# PUT /api/classes/{id}
# ===========================================================================

def test_update_class_as_admin(seeded_client):
    c, db = seeded_client
    class_obj = db.query(Class).first()
    original_year = class_obj.year
    response = c.put(
        f"/api/classes/{class_obj.id}",
        json={"name": "Updated Class"},
        auth=admin_auth(),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["name"] == "Updated Class"
    assert body["data"]["year"] == original_year


def test_update_class_not_found(seeded_client):
    c, _ = seeded_client
    response = c.put("/api/classes/99999", json={"name": "X"}, auth=admin_auth())
    assert response.status_code == 404


def test_update_class_as_non_admin(seeded_client):
    c, db = seeded_client
    create_non_admin(db)
    class_obj = db.query(Class).first()
    response = c.put(
        f"/api/classes/{class_obj.id}",
        json={"name": "Hacked"},
        auth=("teacher1", "teachpass"),
    )
    assert response.status_code == 403


# ===========================================================================
# DELETE /api/classes/{id}
# ===========================================================================

def test_delete_class_as_admin(seeded_client):
    c, db = seeded_client
    class_obj = db.query(Class).first()
    cid = class_obj.id
    response = c.delete(f"/api/classes/{cid}", auth=admin_auth())
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["message"] == "Class deleted successfully"
    db.expire_all()
    assert db.query(Class).filter(Class.id == cid).first() is None


def test_delete_class_not_found(seeded_client):
    c, _ = seeded_client
    response = c.delete("/api/classes/99999", auth=admin_auth())
    assert response.status_code == 404


def test_delete_class_as_non_admin(seeded_client):
    c, db = seeded_client
    create_non_admin(db)
    class_obj = db.query(Class).first()
    response = c.delete(
        f"/api/classes/{class_obj.id}", auth=("teacher1", "teachpass")
    )
    assert response.status_code == 403
