def test_list_requires_auth(client):
    response = client.get("/submissions/", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_list_empty_state(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get("/submissions/")
    assert response.status_code == 200
    assert b"No submissions yet" in response.data


def test_list_shows_submission(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    client.post("/submissions/", data={
        "title": "Test Sub",
        "code": "Set(x, 1)",
        "description": "",
        "test_notes": ""
    })
    response = client.get("/submissions/")
    assert response.status_code == 200
    assert b"Test Sub" in response.data
    assert b"badge-info" in response.data


def test_list_has_new_button(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get("/submissions/")
    assert b"/submissions/new" in response.data


def test_teacher_sees_all_submissions(client):
    # Create as student
    client.post("/auth/login", data={"access_code": "test-student-code"})
    client.post("/submissions/", data={
        "title": "Student Work",
        "code": "Set(x, 1)",
        "description": "",
        "test_notes": ""
    })
    client.get("/auth/logout")
    # Login as teacher
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    response = client.get("/submissions/")
    assert b"Student Work" in response.data
