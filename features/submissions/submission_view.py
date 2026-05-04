from flask import Blueprint, flash, render_template, request, redirect
from libs.auth.require_auth import require_auth
from libs.context.user_context import get_user_profile
from libs.security.rate_limit import limiter
from features.submissions.submission_repository import create_submission, create_version, get_submissions

submissions_bp = Blueprint('submissions', __name__)
limiter.limit("60/minute")(submissions_bp)


@submissions_bp.route('/', methods=['GET'])
@require_auth
def list_submissions():
    profile = get_user_profile()
    submissions = get_submissions(role=profile.role)
    return render_template('submissions/list.html', submissions=submissions)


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
    create_version(submission_id, 1, code, description, test_notes, profile.role)

    flash('Submission created')
    return redirect('/submissions')
