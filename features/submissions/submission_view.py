from flask import Blueprint, flash, render_template, request, redirect, abort
from libs.auth.require_auth import require_auth
from libs.context.user_context import get_user_profile
from libs.security.rate_limit import limiter
from features.attachments.attachment_view import save_attachments
from features.submissions.submission_repository import (
    create_submission, create_version, get_submissions,
    get_submission, get_latest_version, get_version_by_num, get_version_count,
    get_all_versions, get_annotations_for_version, get_remarks_for_submission,
    update_submission_status, archive_submission, unarchive_submission, get_archived_submissions
)

submissions_bp = Blueprint('submissions', __name__)
limiter.limit("60/minute")(submissions_bp)


@submissions_bp.route('/', methods=['GET'])
@require_auth
def list_submissions():
    profile = get_user_profile()
    tab = request.args.get('tab', 'active')
    if tab == 'archived':
        submissions = get_archived_submissions(role=profile.role)
    else:
        submissions = get_submissions(role=profile.role)
    return render_template('submissions/list.html', submissions=submissions, tab=tab)


@submissions_bp.route('/<int:submission_id>', methods=['GET'])
@require_auth
def view(submission_id):
    profile = get_user_profile()
    submission = get_submission(submission_id)
    if not submission:
        abort(404)
    if profile.role == 'student' and submission['role'] != 'student':
        abort(403)

    versions = get_all_versions(submission_id)
    version_num = request.args.get('v', type=int)
    if version_num:
        version = get_version_by_num(submission_id, version_num)
        if not version:
            abort(404)
    else:
        version = versions[0] if versions else None

    annotations = get_annotations_for_version(version['id']) if version else []
    remarks = get_remarks_for_submission(submission_id)

    from features.attachments.attachment_repository import get_attachments_for_version
    attachments = get_attachments_for_version(version['id']) if version else []

    return render_template('submissions/detail.html',
                           submission=submission, version=version, versions=versions,
                           annotations=annotations, remarks=remarks, attachments=attachments)


@submissions_bp.route('/new', methods=['GET'])
@require_auth
def new():
    return render_template('submissions/create.html')


@submissions_bp.route('/', methods=['POST'])
@require_auth
def create():
    title = request.form.get('title', '').strip()
    code = request.form.get('code', '').strip()
    description = request.form.get('description', '').strip()
    test_notes = request.form.get('test_notes', '').strip()

    errors = []
    if not title:
        errors.append('Title is required')
    if not code:
        errors.append('Code is required')

    if errors:
        return render_template('submissions/create.html', errors=errors,
                               title=title, code=code, description=description, test_notes=test_notes)

    profile = get_user_profile()
    submission_id = create_submission(profile.role, title)
    version_id = create_version(submission_id, 1, code, description, test_notes, profile.role)

    files = request.files.getlist('attachments')
    if files:
        save_attachments(files, version_id)

    flash('Submission created')
    return redirect('/submissions')


@submissions_bp.route('/<int:submission_id>/resubmit', methods=['GET'])
@require_auth
def resubmit_form(submission_id):
    profile = get_user_profile()
    submission = get_submission(submission_id)
    if not submission:
        abort(404)
    if profile.role != 'student':
        abort(403)
    if submission['status'] != 'needs_revision':
        flash('Resubmission not available')
        return redirect(f'/submissions/{submission_id}')

    version = get_latest_version(submission_id)
    return render_template('submissions/resubmit.html', submission=submission, version=version)


@submissions_bp.route('/<int:submission_id>/resubmit', methods=['POST'])
@require_auth
def resubmit(submission_id):
    profile = get_user_profile()
    submission = get_submission(submission_id)
    if not submission:
        abort(404)
    if profile.role != 'student':
        abort(403)
    if submission['status'] != 'needs_revision':
        abort(400)

    code = request.form.get('code', '').strip()
    description = request.form.get('description', '').strip()
    test_notes = request.form.get('test_notes', '').strip()

    if not code:
        version = get_latest_version(submission_id)
        return render_template('submissions/resubmit.html', submission=submission,
                               version=version, errors=['Code is required'])

    new_version_num = get_version_count(submission_id) + 1
    version_id = create_version(submission_id, new_version_num, code, description, test_notes, profile.role)
    update_submission_status(submission_id, 'submitted')

    files = request.files.getlist('attachments')
    if files:
        save_attachments(files, version_id)

    flash(f'Version {new_version_num} submitted')
    return redirect(f'/submissions/{submission_id}')


@submissions_bp.route('/<int:submission_id>/diff', methods=['GET'])
@require_auth
def diff(submission_id):
    profile = get_user_profile()
    submission = get_submission(submission_id)
    if not submission:
        abort(404)
    if profile.role == 'student' and submission['role'] != 'student':
        abort(403)

    from_num = request.args.get('from', type=int)
    to_num = request.args.get('to', type=int)

    if from_num and to_num:
        left_version = get_version_by_num(submission_id, from_num)
        right_version = get_version_by_num(submission_id, to_num)
        if not left_version or not right_version:
            abort(404)
        left_code = left_version['code']
        right_code = right_version['code']
        left_label = f"Version {from_num}"
        right_label = f"Version {to_num}"
    else:
        version = get_latest_version(submission_id)
        if not version or not version.get('edited_code'):
            abort(404)
        left_code = version['code']
        right_code = version['edited_code']
        left_label = "Original"
        right_label = "Teacher's Edits"

    diff_lines = _generate_side_by_side(left_code, right_code)

    return render_template('submissions/diff.html',
                           submission=submission, diff_lines=diff_lines,
                           left_label=left_label, right_label=right_label)


def _generate_side_by_side(left_text, right_text):
    """Generate side-by-side diff data."""
    from difflib import SequenceMatcher
    left_lines = left_text.splitlines()
    right_lines = right_text.splitlines()
    matcher = SequenceMatcher(None, left_lines, right_lines)
    result = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            for i, j in zip(range(i1, i2), range(j1, j2)):
                result.append({'left_num': i+1, 'left': left_lines[i], 'left_type': '',
                               'right_num': j+1, 'right': right_lines[j], 'right_type': ''})
        elif tag == 'replace':
            max_len = max(i2 - i1, j2 - j1)
            for k in range(max_len):
                left_num = i1 + k + 1 if k < (i2 - i1) else ''
                left_line = left_lines[i1 + k] if k < (i2 - i1) else ''
                left_type = 'removed' if k < (i2 - i1) else ''
                right_num = j1 + k + 1 if k < (j2 - j1) else ''
                right_line = right_lines[j1 + k] if k < (j2 - j1) else ''
                right_type = 'added' if k < (j2 - j1) else ''
                result.append({'left_num': left_num, 'left': left_line, 'left_type': left_type,
                               'right_num': right_num, 'right': right_line, 'right_type': right_type})
        elif tag == 'delete':
            for i in range(i1, i2):
                result.append({'left_num': i+1, 'left': left_lines[i], 'left_type': 'removed',
                               'right_num': '', 'right': '', 'right_type': ''})
        elif tag == 'insert':
            for j in range(j1, j2):
                result.append({'left_num': '', 'left': '', 'left_type': '',
                               'right_num': j+1, 'right': right_lines[j], 'right_type': 'added'})
    return result


@submissions_bp.route('/<int:submission_id>/archive', methods=['POST'])
@require_auth
def archive(submission_id):
    profile = get_user_profile()
    if profile.role != 'teacher':
        abort(403)
    submission = get_submission(submission_id)
    if not submission:
        abort(404)
    archive_submission(submission_id)
    flash('Submission archived')
    return redirect('/submissions/')


@submissions_bp.route('/<int:submission_id>/unarchive', methods=['POST'])
@require_auth
def unarchive(submission_id):
    profile = get_user_profile()
    if profile.role != 'teacher':
        abort(403)
    submission = get_submission(submission_id)
    if not submission:
        abort(404)
    unarchive_submission(submission_id)
    flash('Submission unarchived')
    return redirect('/submissions/?tab=archived')
