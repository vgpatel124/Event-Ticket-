from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import get_clock
from app.core.clock import FixedClock
from app.core.config import Settings
from app.db.models import Base
from app.db.session import create_db_engine
from app.main import create_app
from tests.postgres import USES_POSTGRES, temporary_postgres_database

TEST_JWT_SECRET = "test-secret-that-is-long-enough-for-hs256"
FAST_BCRYPT_ROUNDS = 4
TEST_NOW = datetime(2026, 1, 15, 12, 0, tzinfo=UTC)


@pytest.fixture
def database_url(tmp_path: Path) -> Iterator[str]:
    if USES_POSTGRES:
        yield from temporary_postgres_database()
        return
    yield f"sqlite:///{tmp_path / 'test.db'}"


@pytest.fixture
def settings(database_url: str) -> Settings:
    return Settings(
        database_url=database_url,
        jwt_secret=TEST_JWT_SECRET,
        bcrypt_rounds=FAST_BCRYPT_ROUNDS,
    )


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(TEST_NOW)


@pytest.fixture
def app(settings: Settings, clock: FixedClock) -> FastAPI:
    engine = create_db_engine(settings.database_url)
    Base.metadata.create_all(engine)
    engine.dispose()
    application = create_app(settings)
    application.dependency_overrides[get_clock] = lambda: clock
    return application


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
