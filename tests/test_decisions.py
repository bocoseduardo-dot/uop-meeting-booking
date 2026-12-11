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
    # same error, same code, same text, not taking in acount the ID
    assert response_not_owner.status_code == 404, response_not_owner.text
    assert response_missing.status_code == 404, response_missing.text
    assert response_not_owner.json()["detail"].replace(str(id_meeting), "ID") == (
        response_missing.json()["detail"].replace("9999", "ID")
    )


def test_student_cannot_accept(api_client, users):
    id_meeting = create_meeting(api_client, users)
    response_student_accepts = api_client.post(
        f"/meetings/{id_meeting}/accept",
        headers=auth_headers(api_client, "student1@example.com"),
    )
    assert response_student_accepts.status_code == 403, response_student_accepts.text


def test_cannot_accept_twice(api_client, users):
    id_meeting = create_meeting(api_client, users)
    responses_first_try = api_client.post(
        f"/meetings/{id_meeting}/accept",
        headers=auth_headers(api_client, "professor@example.com"),
    )
    responses_second_try = api_client.post(
        f"/meetings/{id_meeting}/accept",
        headers=auth_headers(api_client, "professor@example.com"),
    )
    # We have to make sure first worked, and second didnt.
    assert responses_first_try.status_code == 200, responses_first_try.text
    assert responses_second_try.status_code == 409, responses_second_try.text


def test_decline_free_slot(api_client, users):
    id_meeting_st1 = create_meeting(api_client, users, "student1@example.com")
    responses_decline_first = api_client.post(
        f"/meetings/{id_meeting_st1}/decline",
        headers=auth_headers(api_client, "professor@example.com"),
    )
    assert responses_decline_first.status_code == 200, responses_decline_first.text
    create_meeting(api_client, users, "student2@example.com")
