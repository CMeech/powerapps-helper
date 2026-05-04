import json
from features.db.db import get_connection


def _create_submission_with_edit(client):
    """Create a submission as student, then have teacher edit it."""
    client.post("/auth/login", data={"access_code": "test-student-code"})
    client.post("/submissions/", data={
        "title": "Diff Test",
        "code": "Set(x, 1)\nSet(y, 2)",
        "description": "",
        "test_notes": ""
    })
    conn = get_connection()
    sub_id = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    client.get("/auth/logout")

    # Teacher edits
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    client.post(f"/review/{sub_id}", data={
        "status": "approved",
        "edited_code": "Set(x, 10)\nSet(y, 20)\nSet(z, 30)",
        "annotations": "[]",
        "remarks": ""
    })
    client.get("/auth/logout")
    return sub_id


def test_diff_requires_auth(client):
    response = client.get("/submissions/1/diff", follow_redirects=False)
    assert response.status_code == 302


def test_diff_404_when_no_edits(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    client.post("/submissions/", data={
        "title": "No Edit",
        "code": "Set(x, 1)",
        "description": "",
        "test_notes": ""
    })
    conn = get_connection()
    sub_id = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    response = client.get(f"/submissions/{sub_id}/diff")
    assert response.status_code == 404


def test_diff_shows_changes(client):
    sub_id = _create_submission_with_edit(client)
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get(f"/submissions/{sub_id}/diff")
    assert response.status_code == 200
    assert b"Original" in response.data
    assert b"Teacher" in response.data
    assert b"Set(x, 10)" in response.data


def test_diff_not_found_submission(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get("/submissions/999/diff")
    assert response.status_code == 404
