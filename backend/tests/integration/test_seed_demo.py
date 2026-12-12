from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.clock import FixedClock
from app.core.config import Settings
from app.db.models import Event, User
from scripts.seed_demo import run

LOGIN_URL = "/api/auth/login"
EVENTS_URL = "/api/events"
ADMIN_EMAIL = "admin@encore.test"
ADMIN_PASSWORD = "Admin123!"
USER_EMAIL = "user@encore.test"
USER_PASSWORD = "User123!"
MINIMUM_SAMPLE_EVENTS = 6


def count_rows(app: FastAPI, model: type[User] | type[Event]) -> int:
    session_factory: sessionmaker[Session] = app.state.session_factory
    with session_factory() as session:
        return session.scalar(select(func.count()).select_from(model)) or 0


def login(client: TestClient, email: str, password: str) -> dict[str, Any]:
    response = client.post(LOGIN_URL, json={"email": email, "password": password})
    assert response.status_code == 200
    body: dict[str, Any] = response.json()
    return body


def test_seed_demo_creates_an_admin_who_can_log_in(
    client: TestClient, settings: Settings, clock: FixedClock
) -> None:
    exit_code = run(settings, clock)

    body = login(client, ADMIN_EMAIL, ADMIN_PASSWORD)
    assert exit_code == 0
    assert body["user"]["role"] == "admin"


def test_seed_demo_creates_a_normal_user_who_can_log_in(
    client: TestClient, settings: Settings, clock: FixedClock
) -> None:
    exit_code = run(settings, clock)

    body = login(client, USER_EMAIL, USER_PASSWORD)
    assert exit_code == 0
    assert body["user"]["role"] == "user"


def test_seed_demo_stores_hashed_passwords(
    client: TestClient, app: FastAPI, settings: Settings, clock: FixedClock
) -> None:
    run(settings, clock)

    session_factory: sessionmaker[Session] = app.state.session_factory
    with session_factory() as session:
        hashes = session.scalars(select(User.password_hash)).all()
    assert len(hashes) == 2
    assert all(stored.startswith("$2") for stored in hashes)
    assert ADMIN_PASSWORD not in hashes
    assert USER_PASSWORD not in hashes


def test_seed_demo_adds_upcoming_events_in_every_category(
    client: TestClient, settings: Settings, clock: FixedClock
) -> None:
    run(settings, clock)

    token = login(client, USER_EMAIL, USER_PASSWORD)["access_token"]
    response = client.get(EVENTS_URL, headers={"Authorization": f"Bearer {token}"})
    events = response.json()
    assert len(events) >= MINIMUM_SAMPLE_EVENTS
    assert {event["category"] for event in events} == {
        "concert",
        "conference",
        "sports",
        "theatre",
    }


def test_seed_demo_is_idempotent(
    client: TestClient, app: FastAPI, settings: Settings, clock: FixedClock
) -> None:
    first = run(settings, clock)
    events_after_first_run = count_rows(app, Event)
    second = run(settings, clock)

    assert (first, second) == (0, 0)
    assert count_rows(app, User) == 2
    assert count_rows(app, Event) == events_after_first_run
