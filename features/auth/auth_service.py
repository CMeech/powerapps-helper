import uuid
from config.config import getConfig
from libs.auth.profile import Profile
from libs.cache.cache import add_to_cache, get_value
from libs.hash.generate_token import generate_token
from libs.logging.logging import logger


def authenticate(access_code: str) -> Profile | None:
    config = getConfig()
    if config.STUDENT_ACCESS_CODE and access_code == config.STUDENT_ACCESS_CODE:
        role = 'student'
    elif config.TEACHER_ACCESS_CODE and access_code == config.TEACHER_ACCESS_CODE:
        role = 'teacher'
    else:
        logger.warning("Failed login attempt")
        return None

    salt = uuid.uuid4().hex
    token = generate_token(access_code + salt)
    profile = Profile(role=role, token=token)
    add_to_cache(token, profile, 86400)  # 24 hours
    logger.info(f"Authenticated as {role}")
    return profile


def get_user_from_token(token: str) -> Profile | None:
    if token is None:
        return None
    profile: Profile = get_value(token)
    if profile is None:
        logger.debug("Token is invalid or expired")
    return profile
