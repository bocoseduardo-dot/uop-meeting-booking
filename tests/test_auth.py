from operator import call

from sqlalchemy import select

from app.identity import service as identity_service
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


def test_unknown_email_does_the_same_work_as_a_wrong_password(
    api_client, users, monkeypatch
):
    calls = []
    real_verify = identity_service.verify_password

    def counting_verify(password, password_hash):
        calls.append(password_hash)
        return real_verify(password, password_hash)

    monkeypatch.setattr(identity_service, "verify_password", counting_verify)

    response_wrong = api_client.post(
        "/auth/login", json={"email": "student1@example.com", "password": "wrong"}
    )
    assert response_wrong.status_code == 401, response_wrong.text
    assert len(calls) == 1, (
        f"only one call was supposed to be done but {len(calls)!r} were made."
    )
    calls.clear()
    response_bad_email = api_client.post(
        "/auth/login", json={"email": "nobody@example.com", "password": "PASSWORD"}
    )
    assert response_bad_email.status_code == 401, response_bad_email.text
    assert len(calls) == 1, (
        f"only one call was supposed to be done but {len(calls)!r} were made."
    )
