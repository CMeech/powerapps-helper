from dataclasses import dataclass


@dataclass
class Attachment:
    id: int
    version_id: int
    filename: str
    file_path: str
    created_at: str = ''
