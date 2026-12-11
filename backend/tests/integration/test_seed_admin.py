import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.db.models import User
from scripts.seed_admin import run

LOGIN_URL = "/api/auth/login"
REGISTER_URL = "/api/auth/register"
ADMIN_EMAIL = "grace@example.com"
ADMIN_PASSWORD = "admin-password"


@pytest.fixture
def admin_settings(settings: Settings) -> Settings:
    settings.admin_name = "Grace Hopper"
    settings.admin_email = ADMIN_EMAIL
    settings.admin_password = ADMIN_PASSWORD
    return settings


def count_users(app: FastAPI) -> int:
    session_factory: sessionmaker[Session] = app.state.session_factory
    with session_factory() as session:
        return session.scalar(select(func.count()).select_from(User)) or 0


def test_seed_admin_creates_an_admin_who_can_log_in(
    client: TestClient, admin_settings: Settings
) -> None:
    exit_code = run(admin_settings)

    response = client.post(LOGIN_URL, json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert exit_code == 0
    assert response.status_code == 200
    assert response.json()["user"]["role"] == "admin"
    assert response.json()["user"]["name"] == "Grace Hopper"


def test_seed_admin_is_idempotent(
    client: TestClient, app: FastAPI, admin_settings: Settings
) -> None:
    first = run(admin_settings)
    second = run(admin_settings)

    assert (first, second) == (0, 0)
    assert count_users(app) == 1


def test_seed_admin_fails_when_admin_settings_are_missing(
    client: TestClient, app: FastAPI, settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = run(settings)

    assert exit_code == 1
    assert "ADMIN_EMAIL" in capsys.readouterr().err
    assert count_users(app) == 0


def test_seed_admin_fails_when_the_email_belongs_to_a_normal_user(
    client: TestClient, admin_settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    client.post(
        REGISTER_URL,
        json={"name": "Grace", "email": ADMIN_EMAIL, "password": "correct-horse"},
    )

    exit_code = run(admin_settings)

    response = client.post(LOGIN_URL, json={"email": ADMIN_EMAIL, "password": "correct-horse"})
    assert exit_code == 1
    assert "already" in capsys.readouterr().err
    assert response.json()["user"]["role"] == "user"
