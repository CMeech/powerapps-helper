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


def get_submissions(role=None):
    """Get active submissions. If role is 'student', filter to student submissions only."""
    conn = get_connection()
    conn.row_factory = _dict_factory
    if role == 'student':
        rows = conn.execute("""
            SELECT s.*, COUNT(v.id) as version_count
            FROM submissions s
            LEFT JOIN versions v ON v.submission_id = s.id
            WHERE s.archived = 0 AND s.role = 'student'
            GROUP BY s.id
            ORDER BY s.created_at DESC
        """).fetchall()
    else:
        rows = conn.execute("""
            SELECT s.*, COUNT(v.id) as version_count
            FROM submissions s
            LEFT JOIN versions v ON v.submission_id = s.id
            WHERE s.archived = 0
            GROUP BY s.id
            ORDER BY s.created_at DESC
        """).fetchall()
    conn.close()
    return rows


def get_submission(submission_id):
    conn = get_connection()
    conn.row_factory = _dict_factory
    row = conn.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()
    conn.close()
    return row


def get_latest_version(submission_id):
    conn = get_connection()
    conn.row_factory = _dict_factory
    row = conn.execute(
        "SELECT * FROM versions WHERE submission_id = ? ORDER BY version_num DESC LIMIT 1",
        (submission_id,)
    ).fetchone()
    conn.close()
    return row


def get_version_by_num(submission_id, version_num):
    conn = get_connection()
    conn.row_factory = _dict_factory
    row = conn.execute(
        "SELECT * FROM versions WHERE submission_id = ? AND version_num = ?",
        (submission_id, version_num)
    ).fetchone()
    conn.close()
    return row


def get_version_count(submission_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT COUNT(*) FROM versions WHERE submission_id = ?",
        (submission_id,)
    ).fetchone()
    conn.close()
    return row[0]


def get_all_versions(submission_id):
    conn = get_connection()
    conn.row_factory = _dict_factory
    rows = conn.execute(
        "SELECT * FROM versions WHERE submission_id = ? ORDER BY version_num DESC",
        (submission_id,)
    ).fetchall()
    conn.close()
    return rows


def get_annotations_for_version(version_id):
    conn = get_connection()
    conn.row_factory = _dict_factory
    rows = conn.execute(
        "SELECT * FROM annotations WHERE version_id = ? ORDER BY line_number",
        (version_id,)
    ).fetchall()
    conn.close()
    return rows


def get_remarks_for_submission(submission_id):
    conn = get_connection()
    conn.row_factory = _dict_factory
    rows = conn.execute(
        "SELECT * FROM remarks WHERE submission_id = ? ORDER BY created_at DESC",
        (submission_id,)
    ).fetchall()
    conn.close()
    return rows


def update_submission_status(submission_id, status):
    conn = get_connection()
    conn.execute(
        "UPDATE submissions SET status = ?, updated_at = datetime('now') WHERE id = ?",
        (status, submission_id)
    )
    conn.commit()
    conn.close()


def save_edited_code(version_id, edited_code):
    conn = get_connection()
    conn.execute(
        "UPDATE versions SET edited_code = ? WHERE id = ?",
        (edited_code, version_id)
    )
    conn.commit()
    conn.close()


def create_annotation(version_id, line_number, annotation_type, message):
    conn = get_connection()
    conn.execute(
        "INSERT INTO annotations (version_id, line_number, type, message) VALUES (?, ?, ?, ?)",
        (version_id, line_number, annotation_type, message)
    )
    conn.commit()
    conn.close()


def create_remark(submission_id, message):
    conn = get_connection()
    conn.execute(
        "INSERT INTO remarks (submission_id, message) VALUES (?, ?)",
        (submission_id, message)
    )
    conn.commit()
    conn.close()


def delete_annotations_for_version(version_id):
    conn = get_connection()
    conn.execute("DELETE FROM annotations WHERE version_id = ?", (version_id,))
    conn.commit()
    conn.close()


def archive_submission(submission_id):
    conn = get_connection()
    conn.execute("UPDATE submissions SET archived = 1, updated_at = datetime('now') WHERE id = ?", (submission_id,))
    conn.commit()
    conn.close()


def unarchive_submission(submission_id):
    conn = get_connection()
    conn.execute("UPDATE submissions SET archived = 0, updated_at = datetime('now') WHERE id = ?", (submission_id,))
    conn.commit()
    conn.close()


def get_archived_submissions(role=None):
    conn = get_connection()
    conn.row_factory = _dict_factory
    if role == 'student':
        rows = conn.execute("""
            SELECT s.*, COUNT(v.id) as version_count
            FROM submissions s
            LEFT JOIN versions v ON v.submission_id = s.id
            WHERE s.archived = 1 AND s.role = 'student'
            GROUP BY s.id
            ORDER BY s.updated_at DESC
        """).fetchall()
    else:
        rows = conn.execute("""
            SELECT s.*, COUNT(v.id) as version_count
            FROM submissions s
            LEFT JOIN versions v ON v.submission_id = s.id
            WHERE s.archived = 1
            GROUP BY s.id
            ORDER BY s.updated_at DESC
        """).fetchall()
    conn.close()
    return rows


def _dict_factory(cursor, row):
    return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}
