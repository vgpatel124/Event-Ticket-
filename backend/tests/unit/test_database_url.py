import pytest

from app.core.config import Settings

SECRET = "unit-test-secret-that-is-long-enough-123"
NEON_HOST = "user:password@ep-demo.eu-central-1.aws.neon.tech/neondb?sslmode=require"


def database_url_from(raw_url: str) -> str:
    return Settings(database_url=raw_url, jwt_secret=SECRET).database_url


@pytest.mark.parametrize("scheme", ["postgres", "postgresql"])
def test_hosted_postgres_urls_use_the_psycopg_driver(scheme: str) -> None:
    assert database_url_from(f"{scheme}://{NEON_HOST}") == f"postgresql+psycopg://{NEON_HOST}"


def test_postgres_url_that_already_names_the_driver_is_kept() -> None:
    url = f"postgresql+psycopg://{NEON_HOST}"

    assert database_url_from(url) == url


def test_sqlite_url_is_kept() -> None:
    assert database_url_from("sqlite:///./event_booking.db") == "sqlite:///./event_booking.db"
