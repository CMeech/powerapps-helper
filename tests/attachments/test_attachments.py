import io
from features.db.db import get_connection


def _login_student(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})


def _login_teacher(client):
    client.post("/auth/login", data={"access_code": "test-teacher-code"})


def _create_submission_with_attachment(client):
    _login_student(client)
    data = {
        "title": "With Screenshot",
        "code": "Set(x, 1)",
        "description": "desc",
        "test_notes": "notes",
    }
    data["attachments"] = (io.BytesIO(b"fake png data"), "screenshot.png")
    response = client.post("/submissions/", data=data, content_type="multipart/form-data",
                           follow_redirects=False)
    assert response.status_code == 302
    conn = get_connection()
    sub_id = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    return sub_id


def test_upload_on_create(client):
    _login_student(client)
    data = {
        "title": "Upload Test",
        "code": "Set(x, 1)",
        "description": "d",
        "test_notes": "t",
        "attachments": (io.BytesIO(b"fake png"), "test.png"),
    }
    client.post("/submissions/", data=data, content_type="multipart/form-data")
    conn = get_connection()
    row = conn.execute("SELECT * FROM attachments").fetchone()
    conn.close()
    assert row is not None
    assert "test.png" in row[2]  # filename column


def test_upload_on_resubmit(client):
    sub_id = _create_submission_with_attachment(client)
    # Teacher sets needs_revision
    client.get("/auth/logout")
    _login_teacher(client)
    client.post(f"/review/{sub_id}", data={
        "status": "needs_revision",
        "edited_code": "",
        "annotations": "[]",
        "remarks": "redo"
    })
    # Student resubmits with new attachment
    client.get("/auth/logout")
    _login_student(client)
    data = {
        "code": "Set(x, 2)",
        "description": "fixed",
        "test_notes": "retested",
        "attachments": (io.BytesIO(b"new png"), "fix.png"),
    }
    client.post(f"/submissions/{sub_id}/resubmit", data=data, content_type="multipart/form-data")
    conn = get_connection()
    rows = conn.execute("SELECT filename FROM attachments").fetchall()
    conn.close()
    filenames = [r[0] for r in rows]
    assert "fix.png" in filenames


def test_upload_on_review(client):
    _login_student(client)
    client.post("/submissions/", data={
        "title": "For Review",
        "code": "Set(x, 1)",
        "description": "d",
        "test_notes": "t",
    })
    conn = get_connection()
    sub_id = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    client.get("/auth/logout")
    _login_teacher(client)
    data = {
        "status": "approved",
        "edited_code": "",
        "annotations": "[]",
        "remarks": "",
        "attachments": (io.BytesIO(b"teacher png"), "feedback.png"),
    }
    client.post(f"/review/{sub_id}", data=data, content_type="multipart/form-data")
    conn = get_connection()
    row = conn.execute("SELECT filename FROM attachments WHERE filename = 'feedback.png'").fetchone()
    conn.close()
    assert row is not None


def test_view_attachment(client):
    sub_id = _create_submission_with_attachment(client)
    conn = get_connection()
    att_id = conn.execute("SELECT id FROM attachments ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    response = client.get(f"/attachments/{att_id}")
    assert response.status_code == 200


def test_view_attachment_not_found(client):
    _login_student(client)
    response = client.get("/attachments/9999")
    assert response.status_code == 404


def test_invalid_file_type_rejected(client):
    _login_student(client)
    data = {
        "title": "Bad File",
        "code": "Set(x, 1)",
        "description": "d",
        "test_notes": "t",
        "attachments": (io.BytesIO(b"not an image"), "malware.exe"),
    }
    client.post("/submissions/", data=data, content_type="multipart/form-data")
    conn = get_connection()
    row = conn.execute("SELECT * FROM attachments").fetchone()
    conn.close()
    assert row is None


def test_detail_shows_attachments(client):
    sub_id = _create_submission_with_attachment(client)
    response = client.get(f"/submissions/{sub_id}")
    assert response.status_code == 200
    assert b"screenshot.png" in response.data
