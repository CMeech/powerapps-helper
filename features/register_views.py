from features.actuator.health_view import health_bp
from features.dashboard.dashboard_view import dashboard_bp
from features.auth.auth_view import auth_bp
from features.submissions.submission_view import submissions_bp
from features.review.review_view import review_bp
from features.attachments.attachment_view import attachments_bp
from libs.logging.logging import logger
from flask import Flask, redirect


def register_views(app: Flask):
    try:
        app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
        app.register_blueprint(health_bp, url_prefix='/actuator')
        app.register_blueprint(auth_bp, url_prefix='/auth')
        app.register_blueprint(submissions_bp, url_prefix='/submissions')
        app.register_blueprint(review_bp, url_prefix='/review')
        app.register_blueprint(attachments_bp, url_prefix='/attachments')

        @app.route('/')
        def index():
            return redirect('/dashboard')

        # TODO: Remove after confirming CodeMirror works in all contexts
        @app.route('/test/editor')
        def test_editor():
            from flask import render_template
            return render_template('test/editor-test.html')

        logger.info("Views registered successfully")
    except Exception as e:
        logger.fatal(f"Failed to register views: {e}")
