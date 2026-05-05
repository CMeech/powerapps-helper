import os

def get_env_var(var_name, default=None):
    return os.environ.get(var_name, default)

class EnvConfig:
    # Auth
    STUDENT_ACCESS_CODE = get_env_var("STUDENT_ACCESS_CODE", None)
    TEACHER_ACCESS_CODE = get_env_var("TEACHER_ACCESS_CODE", None)

    # Cache
    CACHE_TYPE = get_env_var("PAH_CACHE_TYPE", "SimpleCache")
    CACHE_DEFAULT_TIMEOUT = get_env_var("PAH_CACHE_DEFAULT_TIMEOUT", 600)
    CACHE_REDIS_HOST = get_env_var("PAH_CACHE_REDIS_HOST", "localhost")
    CACHE_REDIS_PORT = get_env_var("PAH_CACHE_REDIS_PORT", 6379)
    CACHE_REDIS_DB = get_env_var("PAH_CACHE_REDIS_DB", 1)
    CACHE_REDIS_PASSWORD = get_env_var("PAH_CACHE_REDIS_PASSWORD", None)
    CACHE_REDIS_URL = get_env_var("PAH_CACHE_REDIS_URL", None)

    # Flask
    EXPLAIN_TEMPLATE_LOADING = get_env_var("EXPLAIN_TEMPLATE_LOADING", False)
    FLASK_PORT = int(get_env_var("FLASK_PORT", 5001))
    FLASK_SECRET_KEY = get_env_var("FLASK_SECRET_KEY", "super_secret_session_key")
    LOG_LEVEL = get_env_var("LOG_LEVEL", "INFO").upper()
    MAX_BODY_SIZE = get_env_var("MAX_BODY_SIZE", 32 * 1024 * 1024)
    MAX_CONTENT_LENGTH = get_env_var("MAX_CONTENT_LENGTH", 32 * 1024 * 1024)
    MAX_FORM_MEMORY_SIZE = get_env_var("MAX_FORM_MEMORY_SIZE", 32 * 1024 * 1024)
    PERMANENT_SESSION_LIFETIME = get_env_var("PERMANENT_SESSION_LIFETIME", 86400)  # 24 hours
    SESSION_COOKIE_DOMAIN = get_env_var("SESSION_COOKIE_DOMAIN", "localhost")
    SESSION_COOKIE_NAME = get_env_var("SESSION_COOKIE_NAME", "session")
    SESSION_COOKIE_SAMESITE = get_env_var("SESSION_COOKIE_SAMESITE", "Strict")
    SESSION_COOKIE_SECURE = get_env_var("SESSION_COOKIE_SECURE", False)

    @property
    def DB_FILE(self):
        return get_env_var("DB_FILE", "stats-data/stats.db")
