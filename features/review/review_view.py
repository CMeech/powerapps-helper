import json
from flask import Blueprint, flash, render_template, request, redirect, abort
from libs.auth.require_auth import require_teacher
from libs.security.rate_limit import limiter
from features.attachments.attachment_view import save_attachments
from features.submissions.submission_repository import (
    get_submission, get_latest_version, get_annotations_for_version,
    update_submission_status, save_edited_code, create_annotation,
    create_remark, delete_annotations_for_version
)

review_bp = Blueprint('review', __name__)
limiter.limit("60/minute")(review_bp)


@review_bp.route('/<int:submission_id>', methods=['GET'])
@require_teacher
def show(submission_id):
    submission = get_submission(submission_id)
    if not submission:
        abort(404)
    version = get_latest_version(submission_id)
    annotations = get_annotations_for_version(version['id']) if version else []
    return render_template('review/review.html',
                           submission=submission, version=version, annotations=annotations)


@review_bp.route('/<int:submission_id>', methods=['POST'])
@require_teacher
def save(submission_id):
    submission = get_submission(submission_id)
    if not submission:
        abort(404)

    version = get_latest_version(submission_id)
    status = request.form.get('status', 'submitted')
    if status not in ('submitted', 'under_review', 'needs_revision', 'approved'):
        status = 'submitted'
    edited_code = request.form.get('edited_code', '').strip()
    remarks_text = request.form.get('remarks', '').strip()
    annotations_json = request.form.get('annotations', '[]')

    # Update status
    update_submission_status(submission_id, status)

    # Save edited code if changed
    if edited_code and edited_code != version['code']:
        save_edited_code(version['id'], edited_code)

    # Replace annotations for this version
    delete_annotations_for_version(version['id'])
    try:
        annotations = json.loads(annotations_json)
        for a in annotations:
            if a.get('message', '').strip():
                create_annotation(version['id'], int(a['line']), a.get('type', 'info'), a['message'])
    except (json.JSONDecodeError, KeyError, ValueError):
        pass

    # Save remarks
    if remarks_text:
        create_remark(submission_id, remarks_text)

    # Save attachments
    files = request.files.getlist('attachments')
    if files:
        save_attachments(files, version['id'])

    flash('Review saved')
    return redirect('/submissions/')
