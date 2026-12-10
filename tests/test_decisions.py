from fastapi import responses

from app.meetings.models import MeetingStatus
from tests.conftest import auth_headers


def create_meeting(client, users, email="student1@example.com"):
    """Request a meeting in the example slot as the given student and return its id."""
    response = client.post(
        "/meetings",
        json={"slot_id": users["slot"], "reason": "Questions about the project"},
        headers=auth_headers(client, email),
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_professor_accepts_meeting_in_own_slot(api_client, users):
    id_meeting = create_meeting(api_client, users)
    response = api_client.post(
        f"/meetings/{id_meeting}/accept",
        headers=auth_headers(api_client, "professor@example.com"),
    )
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "accepted", response.text


def test_other_professor_gets_404(api_client, users):
    id_meeting = create_meeting(api_client, users)
    response_not_owner = api_client.post(
        f"/meetings/{id_meeting}/accept",
        headers=auth_headers(api_client, "professor2@example.com"),
    )
    response_missing = api_client.post(
        f"/meetings/{9999}/accept",
        headers=auth_headers(api_client, "professor2@example.com"),
    )
    assert response_not_owner.status_code == 404, response_not_owner.text
    assert response_missing.status_code == 404, response_missing.text
