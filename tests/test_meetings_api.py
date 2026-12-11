from tests.conftest import auth_headers


def request_slot(client, headers, slot_id, **extra):
    body = {"slot_id": slot_id, "reason": "Questions about the project", **extra}
    return client.post("/meetings", json=body, headers=headers)


def test_request_without_token_returns_401(api_client, users):
    response = request_slot(api_client, {}, users["slot"])
    assert response.status_code == 401


def test_invalid_token_returns_401(api_client, users):
    headers = {"Authorization": "Bearer not-a-real-token"}
    assert api_client.get("/meetings/me", headers=headers).status_code == 401


def test_student_requests_meeting_as_themselves(api_client, users):
    headers = auth_headers(api_client, "student1@example.com")
    response = request_slot(api_client, headers, users["slot"])
    assert response.status_code == 201
    assert response.json()["student_id"] == users["student_1"]
    assert response.json()["status"] == "requested"


def test_student_id_sent_in_the_body_is_ignored(api_client, users):
    headers = auth_headers(api_client, "student1@example.com")
    response = request_slot(
        api_client, headers, users["slot"], student_id=users["student_2"]
    )
    assert response.status_code == 201
    assert response.json()["student_id"] == users["student_1"]


def test_second_request_for_the_same_slot_returns_409(api_client, users):
    first = request_slot(
        api_client, auth_headers(api_client, "student1@example.com"), users["slot"]
    )
    second = request_slot(
        api_client, auth_headers(api_client, "student2@example.com"), users["slot"]
    )
    assert first.status_code == 201
    assert second.status_code == 409


def test_professor_cannot_request_a_meeting(api_client, users):
    headers = auth_headers(api_client, "professor@example.com")
    assert request_slot(api_client, headers, users["slot"]).status_code == 403


def test_unknown_slot_returns_422(api_client, users):
    headers = auth_headers(api_client, "student1@example.com")
    assert request_slot(api_client, headers, 9999).status_code == 422


def test_students_only_see_their_own_meetings(api_client, users):
    student_1 = auth_headers(api_client, "student1@example.com")
    student_2 = auth_headers(api_client, "student2@example.com")
    request_slot(api_client, student_1, users["slot"])

    assert len(api_client.get("/meetings/me", headers=student_1).json()) == 1
    assert api_client.get("/meetings/me", headers=student_2).json() == []


def test_professor_sees_meetings_in_their_own_slots(api_client, users):
    request_slot(
        api_client, auth_headers(api_client, "student1@example.com"), users["slot"]
    )
    headers = auth_headers(api_client, "professor@example.com")
    meetings = api_client.get("/meetings/me", headers=headers).json()
    assert len(meetings) == 1
    assert meetings[0]["slot_id"] == users["slot"]


def test_student_can_request_meeting_without_reason(api_client, users):
    response = api_client.post(
        "/meetings",
        json={"slot_id": users["slot"]},
        headers=auth_headers(api_client, "student1@example.com"),
    )
    assert response.status_code == 201, response.text
    assert response.json()["reason"] is None, (
        f"Created a fake reason when was given None"
    )
