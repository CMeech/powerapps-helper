import os
import pytest
from app import create_app
from features.db.db import get_connection


def apply_schema():
    """Apply the migration SQL to the test database."""
    migrations_dir = os.path.join(os.path.dirname(__file__), '..', 'db', 'migrations')
    conn = get_connection()
    for filename in sorted(os.listdir(migrations_dir)):
        if filename.endswith('.sql'):
            filepath = os.path.join(migrations_dir, filename)
            with open(filepath) as f:
                sql = f.read()
            if '-- migrate:up' in sql:
                up_sql = sql.split('-- migrate:up')[1]
                if '-- migrate:down' in up_sql:
                    up_sql = up_sql.split('-- migrate:down')[0]
                conn.executescript(up_sql)
    conn.close()


def clean_tables():
    """Delete all data from tables."""
    conn = get_connection()
    conn.execute("DELETE FROM attachments")
    conn.execute("DELETE FROM remarks")
    conn.execute("DELETE FROM annotations")
    conn.execute("DELETE FROM versions")
    conn.execute("DELETE FROM submissions")
    conn.commit()
    conn.close()


@pytest.fixture()
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False

    with app.app_context():
        apply_schema()
        clean_tables()

    yield app


@pytest.fixture(autouse=True)
def client(app):
    with app.test_client() as client:
        yield client


@pytest.fixture()
def runner(app):
    with app.test_cli_runner() as runner:
        yield runner
