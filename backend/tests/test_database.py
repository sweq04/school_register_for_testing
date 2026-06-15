import pytest
from app.database import get_engine, get_session

def test_database_engine_created():
    engine = get_engine()
    assert engine is not None
    assert "mysql+pymysql" in str(engine.url)

def test_database_session_created():
    session = next(get_session())
    assert session is not None
    session.close()
