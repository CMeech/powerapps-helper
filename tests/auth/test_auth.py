def test_login_page_renders(client):
    response = client.get("/auth/login")
    assert response.status_code == 200
    assert b"Access Code" in response.data


def test_login_student_success(client):
    response = client.post("/auth/login", data={"access_code": "test-student-code"}, follow_redirects=False)
    assert response.status_code == 302
    assert "/dashboard" in response.headers["Location"]


def test_login_teacher_success(client):
    response = client.post("/auth/login", data={"access_code": "test-teacher-code"}, follow_redirects=False)
    assert response.status_code == 302
    assert "/dashboard" in response.headers["Location"]


def test_login_invalid_code(client):
    response = client.post("/auth/login", data={"access_code": "wrong"}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Invalid access code" in response.data


def test_logout(client):
    # Login first
    client.post("/auth/login", data={"access_code": "test-student-code"})
    # Then logout
    response = client.get("/auth/logout", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_protected_route_redirects_when_unauthenticated(client):
    response = client.get("/dashboard/", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_protected_route_accessible_when_authenticated(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get("/dashboard/")
    assert response.status_code == 200
