def test_new_submission_page_requires_auth(client):
    response = client.get("/submissions/new", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_new_submission_page_renders(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get("/submissions/new")
    assert response.status_code == 200
    assert b"New Submission" in response.data


def test_create_submission_success(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.post("/submissions/", data={
        "title": "My First Submission",
        "code": "Set(myVar, 1)",
        "description": "Sets a variable",
        "test_notes": "Tested in preview"
    }, follow_redirects=False)
    assert response.status_code == 302
    assert "/submissions" in response.headers["Location"]


def test_create_submission_missing_title(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.post("/submissions/", data={
        "title": "",
        "code": "Set(myVar, 1)",
        "description": "",
        "test_notes": ""
    })
    assert response.status_code == 200
    assert b"Title is required" in response.data


def test_create_submission_missing_code(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.post("/submissions/", data={
        "title": "Test",
        "code": "",
        "description": "",
        "test_notes": ""
    })
    assert response.status_code == 200
    assert b"Code is required" in response.data
