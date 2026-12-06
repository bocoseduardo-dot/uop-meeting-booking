from sqlalchemy import select

from app.identity.models import Student
from tests.conftest import PASSWORD


def test_login_with_correct_password_returns_token(api_client, users):
    response = api_client.post(
        "/auth/login", json={"email": "student1@example.com", "password": PASSWORD}
    )
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_wrong_password_and_unknown_email_get_the_same_answer(api_client, users):
    wrong_password = api_client.post(
        "/auth/login", json={"email": "student1@example.com", "password": "wrong"}
    )
    unknown_email = api_client.post(
        "/auth/login", json={"email": "nobody@example.com", "password": "wrong"}
    )
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


def test_passwords_are_stored_hashed(session_factory, users):
    with session_factory() as session:
        student = session.scalar(
            select(Student).where(Student.email == "student1@example.com")
        )
    assert student.password_hash != PASSWORD
    assert student.password_hash.startswith("$argon2")
