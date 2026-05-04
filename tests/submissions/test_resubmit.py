from features.db.db import get_connection


def _create_needs_revision_submission(client):
    """Create a submission and set it to needs_revision."""
    client.post("/auth/login", data={"access_code": "test-student-code"})
    client.post("/submissions/", data={
        "title": "Fix Me",
        "code": "Set(x, 1)",
        "description": "Original",
        "test_notes": "Tested"
    })
    conn = get_connection()
    sub_id = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.execute("UPDATE submissions SET status = 'needs_revision' WHERE id = ?", (sub_id,))
    conn.commit()
    conn.close()
    return sub_id


def test_resubmit_form_renders(client):
    sub_id = _create_needs_revision_submission(client)
    response = client.get(f"/submissions/{sub_id}/resubmit")
    assert response.status_code == 200
    assert b"Resubmit" in response.data
    assert b"Set(x, 1)" in response.data


def test_resubmit_creates_new_version(client):
    sub_id = _create_needs_revision_submission(client)
    response = client.post(f"/submissions/{sub_id}/resubmit", data={
        "code": "Set(x, 2)",
        "description": "Fixed",
        "test_notes": "Retested"
    }, follow_redirects=False)
    assert response.status_code == 302
    conn = get_connection()
    versions = conn.execute("SELECT * FROM versions WHERE submission_id = ? ORDER BY version_num", (sub_id,)).fetchall()
    status = conn.execute("SELECT status FROM submissions WHERE id = ?", (sub_id,)).fetchone()[0]
    conn.close()
    assert len(versions) == 2
    assert status == "submitted"


def test_resubmit_blocked_when_not_needs_revision(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    client.post("/submissions/", data={
        "title": "Good One",
        "code": "Set(x, 1)",
        "description": "",
        "test_notes": ""
    })
    conn = get_connection()
    sub_id = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    response = client.get(f"/submissions/{sub_id}/resubmit", follow_redirects=False)
    assert response.status_code == 302  # redirects with flash


def test_resubmit_blocked_for_teacher(client):
    sub_id = _create_needs_revision_submission(client)
    client.get("/auth/logout")
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    response = client.get(f"/submissions/{sub_id}/resubmit")
    assert response.status_code == 403
