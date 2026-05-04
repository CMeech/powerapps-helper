from features.db.db import get_connection


def create_submission(role, title):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO submissions (role, title) VALUES (?, ?)",
        (role, title)
    )
    submission_id = c.lastrowid
    conn.commit()
    conn.close()
    return submission_id


def create_version(submission_id, version_num, code, description, test_notes, created_by):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO versions (submission_id, version_num, code, description, test_notes, created_by) VALUES (?, ?, ?, ?, ?, ?)",
        (submission_id, version_num, code, description, test_notes, created_by)
    )
    conn.commit()
    conn.close()
