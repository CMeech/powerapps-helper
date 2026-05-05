from features.db.db import get_connection


def _create_approved_submission(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    client.post("/submissions/", data={
        "title": "Archive Me",
        "code": "Set(x, 1)",
        "description": "",
        "test_notes": ""
    })
    conn = get_connection()
    sub_id = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.execute("UPDATE submissions SET status = 'approved' WHERE id = ?", (sub_id,))
    conn.commit()
    conn.close()
    client.get("/auth/logout")
    return sub_id


def test_archive_submission(client):
    sub_id = _create_approved_submission(client)
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    response = client.post(f"/submissions/{sub_id}/archive", follow_redirects=False)
    assert response.status_code == 302
    conn = get_connection()
    row = conn.execute("SELECT archived FROM submissions WHERE id = ?", (sub_id,)).fetchone()
    conn.close()
    assert row[0] == 1


def test_unarchive_submission(client):
    sub_id = _create_approved_submission(client)
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    client.post(f"/submissions/{sub_id}/archive")
    response = client.post(f"/submissions/{sub_id}/unarchive", follow_redirects=False)
    assert response.status_code == 302
    conn = get_connection()
    row = conn.execute("SELECT archived FROM submissions WHERE id = ?", (sub_id,)).fetchone()
    conn.close()
    assert row[0] == 0


def test_archived_not_in_active_list(client):
    sub_id = _create_approved_submission(client)
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    client.post(f"/submissions/{sub_id}/archive")
    response = client.get("/submissions/")
    assert b"Archive Me" not in response.data


def test_archived_in_archived_tab(client):
    sub_id = _create_approved_submission(client)
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    client.post(f"/submissions/{sub_id}/archive")
    response = client.get("/submissions/?tab=archived")
    assert b"Archive Me" in response.data


def test_student_cannot_archive(client):
    sub_id = _create_approved_submission(client)
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.post(f"/submissions/{sub_id}/archive")
    assert response.status_code == 403


def test_student_sees_archived_tab(client):
    sub_id = _create_approved_submission(client)
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    client.post(f"/submissions/{sub_id}/archive")
    client.get("/auth/logout")
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get("/submissions/?tab=archived")
    assert b"Archive Me" in response.data
    assert b"Unarchive" not in response.data
