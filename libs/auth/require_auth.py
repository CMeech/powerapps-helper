from flask import redirect, session
from functools import wraps
from features.auth.auth_service import get_user_from_token
from libs.context.user_context import set_user_profile
from libs.logging.logging import logger


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = session.get('auth_token')
        profile = get_user_from_token(token)
        if profile is None:
            return redirect('/auth/login')
        set_user_profile(profile)
        return f(*args, **kwargs)
    return wrapper


def require_teacher(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = session.get('auth_token')
        profile = get_user_from_token(token)
        if profile is None:
            return redirect('/auth/login')
        if profile.role != 'teacher':
            from flask import flash
            flash('Access denied')
            return redirect('/dashboard')
        set_user_profile(profile)
        return f(*args, **kwargs)
    return wrapper
