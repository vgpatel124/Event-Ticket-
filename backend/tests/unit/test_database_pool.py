from typing import Any

import pytest
from pydantic import ValidationError
from sqlalchemy import Engine, event
from sqlalchemy.pool import NullPool, QueuePool

from app.core.config import Settings
from app.main import create_app

SECRET = "unit-test-secret-that-is-long-enough-123"
NEON_URL = "postgresql://user:password@ep-demo-pooler.eu-central-1.aws.neon.tech/neondb"
DRIVER_DEFAULT = "driver default"


class ConnectionBlockedError(Exception):
    pass


def app_engine() -> Engine:
    app = create_app(Settings(database_url=NEON_URL, jwt_secret=SECRET))
    engine: Engine = app.state.session_factory.kw["bind"]
    return engine


def connection_options(engine: Engine) -> dict[str, Any]:
    options: dict[str, Any] = {}

    def capture_and_block(
        dialect: object, record: object, arguments: object, parameters: dict[str, Any]
    ) -> None:
        options.update(parameters)
        raise ConnectionBlockedError

    event.listen(engine, "do_connect", capture_and_block)
    with pytest.raises(ConnectionBlockedError):
        engine.connect()
    return options


def test_keeps_a_connection_pool_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_POOL", raising=False)

    assert isinstance(app_engine().pool, QueuePool)


def test_serverless_pool_keeps_no_idle_connections(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_POOL", "serverless")

    assert isinstance(app_engine().pool, NullPool)


def test_serverless_pool_turns_off_prepared_statements(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_POOL", "serverless")

    options = connection_options(app_engine())

    assert options.get("prepare_threshold", DRIVER_DEFAULT) is None


def test_rejects_an_unknown_database_pool(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_POOL", "unlimited")

    with pytest.raises(ValidationError):
        Settings(database_url=NEON_URL, jwt_secret=SECRET)
