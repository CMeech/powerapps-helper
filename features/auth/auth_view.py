from flask import Blueprint, flash, render_template, request, redirect, session
from libs.security.rate_limit import limiter
from libs.cache.cache import remove_from_cache
from features.auth.auth_service import authenticate

auth_bp = Blueprint('auth', __name__)
limiter.limit("60/minute")(auth_bp)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        access_code = request.form.get('access_code', '')
        profile = authenticate(access_code)
        if profile is not None:
            session['auth_token'] = profile.token
            session.permanent = True
            return redirect('/dashboard')
        else:
            flash('Invalid access code')
            return render_template('auth/login.html')
    return render_template('auth/login.html')


@auth_bp.route('/logout', methods=['GET'])
def logout():
    token = session.pop('auth_token', None)
    if token:
        remove_from_cache(token)
    return redirect('/auth/login')
