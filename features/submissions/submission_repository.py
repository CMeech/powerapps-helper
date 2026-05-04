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


def _dict_factory(cursor, row):
    return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}
