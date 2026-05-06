from typing import List

from features.attachments.attachment import Attachment
from features.db.db import fetch_all, execute_modifying_query


def create_attachment(version_id: int, filename: str, file_path: str) -> None:
    execute_modifying_query(
        "INSERT INTO attachments (version_id, filename, file_path) VALUES (?, ?, ?)",
        (version_id, filename, file_path)
    )


def get_attachments_for_version(version_id: int) -> List[Attachment]:
    rows = fetch_all(
        "SELECT id, version_id, filename, file_path, created_at FROM attachments WHERE version_id = ? ORDER BY id",
        (version_id,)
    )
    return [Attachment(*row) for row in rows]


def get_attachment_by_id(attachment_id: int):
    from features.db.db import fetch_one
    row = fetch_one(
        "SELECT id, version_id, filename, file_path, created_at FROM attachments WHERE id = ?",
        (attachment_id,)
    )
    return Attachment(*row) if row else None
