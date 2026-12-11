from fastapi import responses
from sqlalchemy.util import b

from tests.conftest import api_client, auth_headers

SLOT = {
    "starts_at": "2027-02-01T10:00:00",
    "ends_at": "2027-02-01T10:30:00",
    "location": "Office 12",
}


def test_professor_publishes_slot_in_own_name(api_client, users):
    response = api_client.post(
        "/slots", json=SLOT, headers=auth_headers(api_client, "professor@example.com")
    )
    assert response.status_code == 201, response.text


def test_professor_id_in_the_body_is_ignored(api_client, users):
    new_slot = {**SLOT, "professor_id": users["professor_2"]}
    response = api_client.post(
        "/slots",
        json=new_slot,
        headers=auth_headers(api_client, "professor@example.com"),
    )
    body = response.json()
    assert response.status_code == 201, response.text
    assert body["professor"]["name"] == "Test Professor", (
        f"expected professor1, but given{body['professor']['name']!r}"
    )


def test_student_cannot_publish_slot(api_client, users):
    response = api_client.post(
        "/slots", json=SLOT, headers=auth_headers(api_client, "student1@example.com")
    )
    assert response.status_code == 403, response.text


def test_publish_without_token_returns_401(api_client, users):
    response = api_client.post("/slots", json=SLOT)
    assert response.status_code == 401, response.text
