def test_dashboard_redirects_when_unauthenticated(client):
    response = client.get("/dashboard/", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_dashboard_accessible_as_student(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get("/dashboard/")
    assert response.status_code == 200
    assert b"Welcome, Student" in response.data


def test_dashboard_accessible_as_teacher(client):
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    response = client.get("/dashboard/")
    assert response.status_code == 200
    assert b"Welcome, Teacher" in response.data


def test_dashboard_has_nav_links(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get("/dashboard/")
    assert b"/submissions" in response.data
    assert b"Logout" in response.data
