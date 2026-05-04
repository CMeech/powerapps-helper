import json
from features.db.db import get_connection


def _create_student_submission(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    client.post("/submissions/", data={
        "title": "Review Me",
        "code": "Set(x, 1)\nSet(y, 2)",
        "description": "Two vars",
        "test_notes": "Works"
    })
    conn = get_connection()
    row = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    client.get("/auth/logout")
    return row[0]


def test_review_requires_teacher(client):
    sub_id = _create_student_submission(client)
    client.post("/auth/login", data={"access_code": "test-student-code"})
    response = client.get(f"/review/{sub_id}", follow_redirects=False)
    assert response.status_code == 302
    assert "/dashboard" in response.headers["Location"]


def test_review_page_renders(client):
    sub_id = _create_student_submission(client)
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    response = client.get(f"/review/{sub_id}")
    assert response.status_code == 200
    assert b"Review: Review Me" in response.data


def test_review_not_found(client):
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    response = client.get("/review/999")
    assert response.status_code == 404


def test_save_review_updates_status(client):
    sub_id = _create_student_submission(client)
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    response = client.post(f"/review/{sub_id}", data={
        "status": "approved",
        "edited_code": "",
        "annotations": "[]",
        "remarks": ""
    }, follow_redirects=False)
    assert response.status_code == 302
    conn = get_connection()
    row = conn.execute("SELECT status FROM submissions WHERE id = ?", (sub_id,)).fetchone()
    conn.close()
    assert row[0] == "approved"


def test_save_review_with_annotations(client):
    sub_id = _create_student_submission(client)
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    annotations = json.dumps([{"line": 1, "type": "error", "message": "Fix this"}])
    client.post(f"/review/{sub_id}", data={
        "status": "needs_revision",
        "edited_code": "",
        "annotations": annotations,
        "remarks": "Please revise"
    })
    conn = get_connection()
    ann = conn.execute("SELECT * FROM annotations").fetchall()
    rem = conn.execute("SELECT * FROM remarks WHERE submission_id = ?", (sub_id,)).fetchall()
    conn.close()
    assert len(ann) == 1
    assert len(rem) == 1


def test_save_review_with_edited_code(client):
    sub_id = _create_student_submission(client)
    client.post("/auth/login", data={"access_code": "test-teacher-code"})
    client.post(f"/review/{sub_id}", data={
        "status": "approved",
        "edited_code": "Set(x, 10)\nSet(y, 20)",
        "annotations": "[]",
        "remarks": ""
    })
    conn = get_connection()
    row = conn.execute("SELECT edited_code FROM versions WHERE submission_id = ?", (sub_id,)).fetchone()
    conn.close()
    assert row[0] == "Set(x, 10)\nSet(y, 20)"
