from datetime import timedelta
from typing import Any

import pytest
from fastapi import FastAPI
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import Event
from app.domain.enums import Category
from app.events.repository import SqlAlchemyEventRepository
from tests.conftest import TEST_NOW


def build_event(**overrides: Any) -> Event:
    fields: dict[str, Any] = {
        "code": "JAZZ-2026",
        "name": "Jazz Night",
        "venue": "Blue Note",
        "category": Category.CONCERT,
        "starts_at": TEST_NOW + timedelta(days=10),
        "ticket_price_cents": 2500,
        "seats_available": 100,
        "created_at": TEST_NOW,
        "updated_at": TEST_NOW,
    }
    fields.update(overrides)
    return Event(**fields)


def insert(app: FastAPI, *events: Event) -> None:
    session_factory: sessionmaker[Session] = app.state.session_factory
    with session_factory() as session:
        session.add_all(events)
        session.commit()


def test_database_rejects_a_negative_ticket_price(app: FastAPI) -> None:
    with pytest.raises(IntegrityError, match="ck_events_ticket_price_not_negative"):
        insert(app, build_event(ticket_price_cents=-1))


def test_database_rejects_negative_seats(app: FastAPI) -> None:
    with pytest.raises(IntegrityError, match="ck_events_seats_available_not_negative"):
        insert(app, build_event(seats_available=-1))


def test_database_rejects_a_duplicate_event_code(app: FastAPI) -> None:
    insert(app, build_event())

    with pytest.raises(IntegrityError, match=r"(?i)unique"):
        insert(app, build_event(name="Another Night"))


def test_other_integrity_errors_are_not_reported_as_a_duplicate_code(app: FastAPI) -> None:
    session_factory: sessionmaker[Session] = app.state.session_factory
    with session_factory() as session, pytest.raises(IntegrityError, match="seats_available"):
        SqlAlchemyEventRepository(session).add(build_event(seats_available=-1))
