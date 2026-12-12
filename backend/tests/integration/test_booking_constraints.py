from datetime import timedelta
from typing import Any

import pytest
from fastapi import FastAPI
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import Booking, Event, User
from app.domain.enums import BookingStatus, Category, Role
from tests.conftest import TEST_NOW


@pytest.fixture
def ids(app: FastAPI) -> tuple[int, int]:
    session_factory: sessionmaker[Session] = app.state.session_factory
    with session_factory() as session:
        user = User(name="Ada", email="ada@example.com", password_hash="x", role=Role.USER)
        event = Event(
            code="JAZZ",
            name="Jazz Night",
            venue="Blue Note",
            category=Category.CONCERT,
            starts_at=TEST_NOW + timedelta(days=5),
            ticket_price_cents=2500,
            seats_available=10,
            created_at=TEST_NOW,
            updated_at=TEST_NOW,
        )
        session.add_all([user, event])
        session.commit()
        return user.id, event.id


def insert_booking(app: FastAPI, **fields: Any) -> None:
    session_factory: sessionmaker[Session] = app.state.session_factory
    values: dict[str, Any] = {
        "tickets": 1,
        "unit_price_cents": 2500,
        "total_price_cents": 2500,
        "status": BookingStatus.CONFIRMED,
        "booked_at": TEST_NOW,
    }
    values.update(fields)
    with session_factory() as session:
        session.add(Booking(**values))
        session.commit()


def test_database_rejects_a_booking_with_zero_tickets(app: FastAPI, ids: tuple[int, int]) -> None:
    user_id, event_id = ids
    with pytest.raises(IntegrityError, match="ck_bookings_tickets_at_least_one"):
        insert_booking(app, user_id=user_id, event_id=event_id, tickets=0)


def test_database_rejects_a_negative_total_price(app: FastAPI, ids: tuple[int, int]) -> None:
    user_id, event_id = ids
    with pytest.raises(IntegrityError, match="ck_bookings_total_price_not_negative"):
        insert_booking(app, user_id=user_id, event_id=event_id, total_price_cents=-1)


def test_database_rejects_an_unknown_user(app: FastAPI, ids: tuple[int, int]) -> None:
    _, event_id = ids
    with pytest.raises(IntegrityError, match=r"(?i)foreign key"):
        insert_booking(app, user_id=999, event_id=event_id)


def test_database_rejects_an_unknown_event(app: FastAPI, ids: tuple[int, int]) -> None:
    user_id, _ = ids
    with pytest.raises(IntegrityError, match=r"(?i)foreign key"):
        insert_booking(app, user_id=user_id, event_id=999)
