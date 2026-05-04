def _create_submission(client):
    """Helper to create a submission and return the redirect location."""
    response = client.post("/submissions/", data={
        "title": "Test Sub",
        "code": "Set(x, 1)",
        "description": "Does stuff",
        "test_notes": "Tested it"
    }, follow_redirects=False)
    # Extract ID from the DB since redirect goes to /submissions
    from features.db.db import get_connection
    conn = get_connection()
    row = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return row[0]


def test_view_requires_auth(client):
    response = client.get("/submissions/1", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_view_not_found(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get("/submissions/999")
    assert response.status_code == 404


def test_view_submission_as_student(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    sub_id = _create_submission(client)
    response = client.get(f"/submissions/{sub_id}")
    assert response.status_code == 200
    assert b"Test Sub" in response.data
    assert b"Does stuff" in response.data
    assert b"Tested it" in response.data


def test_view_submission_as_teacher(client):
    # Create as student
    client.post("/auth/login", data={"access_code": "test-student-code"})
    sub_id = _create_submission(client)
    client.get("/auth/logout")
    # View as teacher
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    response = client.get(f"/submissions/{sub_id}")
    assert response.status_code == 200
    assert b"Test Sub" in response.data
    assert b"Review" in response.data


def test_teacher_sees_review_button(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    sub_id = _create_submission(client)
    client.get("/auth/logout")
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    response = client.get(f"/submissions/{sub_id}")
    assert b"/review/" in response.data


def test_student_does_not_see_review_button(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    sub_id = _create_submission(client)
    response = client.get(f"/submissions/{sub_id}")
    assert b"/review/" not in response.data
