from features.db.db import get_connection


def _create_multi_version_submission(client):
    """Create a submission with 2 versions."""
    client.post("/auth/login", data={"access_code": "test-student-code"})
    client.post("/submissions/", data={
        "title": "Multi Version",
        "code": "Set(x, 1)",
        "description": "v1",
        "test_notes": ""
    })
    conn = get_connection()
    sub_id = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.execute("UPDATE submissions SET status = 'needs_revision' WHERE id = ?", (sub_id,))
    conn.commit()
    conn.close()
    client.post(f"/submissions/{sub_id}/resubmit", data={
        "code": "Set(x, 2)",
        "description": "v2",
        "test_notes": "fixed"
    })
    return sub_id


def test_version_history_shown(client):
    sub_id = _create_multi_version_submission(client)
    response = client.get(f"/submissions/{sub_id}")
    assert response.status_code == 200
    assert b"Version History" in response.data
    assert b"v1" in response.data
    assert b"v2" in response.data


def test_view_specific_version(client):
    sub_id = _create_multi_version_submission(client)
    response = client.get(f"/submissions/{sub_id}?v=1")
    assert response.status_code == 200
    assert b"Set(x, 1)" in response.data


def test_compare_versions_link(client):
    sub_id = _create_multi_version_submission(client)
    response = client.get(f"/submissions/{sub_id}")
    assert b"Compare Versions" in response.data
    assert b"/diff" in response.data


def test_version_history_hidden_for_single_version(client):
    client.post("/auth/login", data={"access_code": "test-student-code"})
    client.post("/submissions/", data={
        "title": "Single",
        "code": "Set(x, 1)",
        "description": "",
        "test_notes": ""
    })
    conn = get_connection()
    sub_id = conn.execute("SELECT id FROM submissions ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    response = client.get(f"/submissions/{sub_id}")
    assert b"Compare Versions" not in response.data
