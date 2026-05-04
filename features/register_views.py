from features.actuator.health_view import health_bp
from features.dashboard.dashboard_view import dashboard_bp
from features.auth.auth_view import auth_bp
from libs.logging.logging import logger
from flask import Flask, redirect


def register_views(app: Flask):
    try:
        app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
        app.register_blueprint(health_bp, url_prefix='/actuator')
        app.register_blueprint(auth_bp, url_prefix='/auth')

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
