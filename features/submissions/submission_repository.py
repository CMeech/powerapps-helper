from features.db.db import get_connection


def create_submission(role, title):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO submissions (role, title) VALUES (?, ?)", (role, title))
        conn.commit()
        return c.lastrowid


def create_version(submission_id, version_num, code, description, test_notes, created_by):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute(
            "INSERT INTO versions (submission_id, version_num, code, description, test_notes, created_by) VALUES (?, ?, ?, ?, ?, ?)",
            (submission_id, version_num, code, description, test_notes, created_by)
        )
        conn.commit()
        return c.lastrowid


def get_submissions(role=None):
    with get_connection() as conn:
        conn.row_factory = _dict_factory
        if role == 'student':
            return conn.execute("""
                SELECT s.*, COUNT(v.id) as version_count
                FROM submissions s
                LEFT JOIN versions v ON v.submission_id = s.id
                WHERE s.archived = 0 AND s.role = 'student'
                GROUP BY s.id
                ORDER BY s.created_at DESC
            """).fetchall()
        else:
            return conn.execute("""
                SELECT s.*, COUNT(v.id) as version_count
                FROM submissions s
                LEFT JOIN versions v ON v.submission_id = s.id
                WHERE s.archived = 0
                GROUP BY s.id
                ORDER BY s.created_at DESC
            """).fetchall()


def get_submission(submission_id):
    with get_connection() as conn:
        conn.row_factory = _dict_factory
        return conn.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()


def get_latest_version(submission_id):
    with get_connection() as conn:
        conn.row_factory = _dict_factory
        return conn.execute(
            "SELECT * FROM versions WHERE submission_id = ? ORDER BY version_num DESC LIMIT 1",
            (submission_id,)
        ).fetchone()


def get_version_by_num(submission_id, version_num):
    with get_connection() as conn:
        conn.row_factory = _dict_factory
        return conn.execute(
            "SELECT * FROM versions WHERE submission_id = ? AND version_num = ?",
            (submission_id, version_num)
        ).fetchone()


def get_version_count(submission_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM versions WHERE submission_id = ?",
            (submission_id,)
        ).fetchone()[0]


def get_all_versions(submission_id):
    with get_connection() as conn:
        conn.row_factory = _dict_factory
        return conn.execute(
            "SELECT * FROM versions WHERE submission_id = ? ORDER BY version_num DESC",
            (submission_id,)
        ).fetchall()


def get_annotations_for_version(version_id):
    with get_connection() as conn:
        conn.row_factory = _dict_factory
        return conn.execute(
            "SELECT * FROM annotations WHERE version_id = ? ORDER BY line_number",
            (version_id,)
        ).fetchall()


def get_remarks_for_submission(submission_id):
    with get_connection() as conn:
        conn.row_factory = _dict_factory
        return conn.execute(
            "SELECT * FROM remarks WHERE submission_id = ? ORDER BY created_at DESC",
            (submission_id,)
        ).fetchall()


def update_submission_status(submission_id, status):
    with get_connection() as conn:
        conn.execute(
            "UPDATE submissions SET status = ?, updated_at = datetime('now') WHERE id = ?",
            (status, submission_id)
        )
        conn.commit()


def save_edited_code(version_id, edited_code):
    with get_connection() as conn:
        conn.execute("UPDATE versions SET edited_code = ? WHERE id = ?", (edited_code, version_id))
        conn.commit()


def create_annotation(version_id, line_number, annotation_type, message):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO annotations (version_id, line_number, type, message) VALUES (?, ?, ?, ?)",
            (version_id, line_number, annotation_type, message)
        )
        conn.commit()


def create_remark(submission_id, message):
    with get_connection() as conn:
        conn.execute("INSERT INTO remarks (submission_id, message) VALUES (?, ?)", (submission_id, message))
        conn.commit()


def delete_annotations_for_version(version_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM annotations WHERE version_id = ?", (version_id,))
        conn.commit()


def archive_submission(submission_id):
    with get_connection() as conn:
        conn.execute("UPDATE submissions SET archived = 1, updated_at = datetime('now') WHERE id = ?", (submission_id,))
        conn.commit()


def unarchive_submission(submission_id):
    with get_connection() as conn:
        conn.execute("UPDATE submissions SET archived = 0, updated_at = datetime('now') WHERE id = ?", (submission_id,))
        conn.commit()


def get_archived_submissions(role=None):
    with get_connection() as conn:
        conn.row_factory = _dict_factory
        if role == 'student':
            return conn.execute("""
                SELECT s.*, COUNT(v.id) as version_count
                FROM submissions s
                LEFT JOIN versions v ON v.submission_id = s.id
                WHERE s.archived = 1 AND s.role = 'student'
                GROUP BY s.id
                ORDER BY s.updated_at DESC
            """).fetchall()
        else:
            return conn.execute("""
                SELECT s.*, COUNT(v.id) as version_count
                FROM submissions s
                LEFT JOIN versions v ON v.submission_id = s.id
                WHERE s.archived = 1
                GROUP BY s.id
                ORDER BY s.updated_at DESC
            """).fetchall()


def _dict_factory(cursor, row):
    return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}
