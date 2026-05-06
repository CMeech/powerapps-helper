import os

from flask import Blueprint, abort, send_file
from werkzeug.utils import secure_filename

from features.attachments import attachment_repository
from features.submissions.submission_repository import get_submission, get_latest_version
from libs.auth.require_auth import require_auth
from libs.context.user_context import get_user_profile
from libs.security.rate_limit import limiter

attachments_bp = Blueprint('attachments', __name__)
limiter.limit("60/minute")(attachments_bp)

APP_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UPLOAD_FOLDER = os.path.join(APP_ROOT, 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_attachments(files, version_id):
    """Save uploaded files for a version. `files` is a list of FileStorage objects."""
    for file in files:
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            folder = os.path.join(UPLOAD_FOLDER, str(version_id))
            os.makedirs(folder, exist_ok=True)
            file_path = os.path.join(folder, filename)
            file.save(file_path)
            attachment_repository.create_attachment(version_id, filename, file_path)


@attachments_bp.route('/<int:attachment_id>', methods=['GET'])
@require_auth
def view(attachment_id):
    attachment = attachment_repository.get_attachment_by_id(attachment_id)
    if not attachment:
        abort(404)

    # Access check: find the submission via version
    from features.db.db import fetch_one
    version_row = fetch_one("SELECT submission_id FROM versions WHERE id = ?", (attachment.version_id,))
    if not version_row:
        abort(404)

    submission = get_submission(version_row[0])
    if not submission:
        abort(404)

    profile = get_user_profile()
    if profile.role == 'student' and submission['role'] != 'student':
        abort(403)

    return send_file(attachment.file_path, mimetype=_mime_type(attachment.filename))


def _mime_type(filename):
    ext = filename.rsplit('.', 1)[1].lower()
    types = {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg',
             'gif': 'image/gif', 'webp': 'image/webp'}
    return types.get(ext, 'application/octet-stream')
