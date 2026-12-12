import os
from collections.abc import Iterator
from uuid import uuid4

from sqlalchemy import create_engine, make_url, text

from app.core.config import use_psycopg_driver

POSTGRES_ADMIN_URL = use_psycopg_driver(os.environ.get("TEST_DATABASE_URL", ""))
USES_POSTGRES = bool(POSTGRES_ADMIN_URL)
SQLITE_ONLY_REASON = "checks a SQLite setting; PostgreSQL always enforces this"


def temporary_postgres_database() -> Iterator[str]:
    name = f"test_{uuid4().hex}"
    admin = create_engine(POSTGRES_ADMIN_URL, isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        connection.execute(text(f'CREATE DATABASE "{name}"'))
    try:
        yield make_url(POSTGRES_ADMIN_URL).set(database=name).render_as_string(hide_password=False)
    finally:
        with admin.connect() as connection:
            connection.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))
        admin.dispose()
