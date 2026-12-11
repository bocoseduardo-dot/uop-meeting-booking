"""Shared fixtures for the API tests: an in-memory database and example users."""

import os

# The application refuses to start without JWT_SECRET_KEY (fail fast), and the
# key is read when app modules are imported. It must be set before the imports
# below, so they are not at the top of the file on purpose.
os.environ.setdefault("JWT_SECRET_KEY", "test-only-key-not-a-real-secret-0123456789")

from datetime import datetime  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.identity.models import Professor, Student
from app.identity.security import hash_password
from app.main import app
from app.shared.database import Base, get_db
from app.slots.models import Slot

PASSWORD = "correct-password"


@pytest.fixture
def session_factory():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(bind=engine)
    yield sessionmaker(bind=engine)
    engine.dispose()


@pytest.fixture
def api_client(session_factory):
    def override_get_db():
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def users(session_factory):
    """Two professors (the first with one slot) and two students. Returns their ids."""
    with session_factory() as session:
        professor = Professor(
            name="Test Professor",
            email="professor@example.com",
            password_hash=hash_password(PASSWORD),
        )
        professor_2 = Professor(
            name="Test Professor 2",
            email="professor2@example.com",
            password_hash=hash_password(PASSWORD),
        )
        student_1 = Student(
            name="Test Student 1",
            email="student1@example.com",
            password_hash=hash_password(PASSWORD),
        )
        student_2 = Student(
            name="Test Student 2",
            email="student2@example.com",
            password_hash=hash_password(PASSWORD),
        )
        slot = Slot(
            professor=professor,
            starts_at=datetime(2027, 1, 11, 10, 0),
            ends_at=datetime(2027, 1, 11, 10, 30),
            location="Office 12",
        )
        session.add_all([professor, professor_2, student_1, student_2, slot])
        session.commit()
        return {
            "professor": professor.id,
            "professor_2": professor_2.id,
            "student_1": student_1.id,
            "student_2": student_2.id,
            "slot": slot.id,
        }


def auth_headers(client: TestClient, email: str, password: str = PASSWORD) -> dict:
    """Log in and return the header that identifies the user in later requests."""
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
