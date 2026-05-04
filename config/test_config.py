from config.env_config import EnvConfig

class TestConfig(EnvConfig):
    DB_FILE = "stats-data/test.db"
    STUDENT_ACCESS_CODE = "test-student-code"
    TEACHER_ACCESS_CODE = "test-teacher-code"
