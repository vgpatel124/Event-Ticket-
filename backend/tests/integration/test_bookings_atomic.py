from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.bookings.repository import SqlAlchemyBookingRepository
from app.db.models import Booking
from app.db.session import BUSY_TIMEOUT_MILLISECONDS
from app.domain.errors import InsufficientSeatsError
from app.events.repository import SqlAlchemyEventRepository
from tests.conftest import TEST_NOW
from tests.integration.auth_helpers import admin_headers, user_headers
from tests.integration.booking_helpers import book_url, create_event, seats_left
from tests.integration.booking_world import (
    build_service,
    seats_and_bookings,
    seed_user_and_event,
    session_factory,
)
from tests.postgres import SQLITE_ONLY_REASON, USES_POSTGRES

THREADS = 8
SEATS = 5


class InsertFailedError(Exception):
    pass


class FailingBookingRepository(SqlAlchemyBookingRepository):
    def add(self, booking: Booking) -> Booking:
        raise InsertFailedError


def test_started_event_returns_400_and_keeps_seats(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(
        client, admin, starts_at=(TEST_NOW - timedelta(hours=1)).isoformat(), seats_available=10
    )

    response = client.post(book_url(event_id), json={"tickets": 1}, headers=user_headers(client))

    assert response.status_code == 400
    assert response.json() == {
        "error": "EVENT_ALREADY_STARTED",
        "message": "This event has already started.",
    }
    assert seats_left(client, admin, event_id) == 10


def test_event_starting_right_now_cannot_be_booked(client: TestClient, app: FastAPI) -> None:
    event_id = create_event(client, admin_headers(client, app), starts_at=TEST_NOW.isoformat())

    response = client.post(book_url(event_id), json={"tickets": 1}, headers=user_headers(client))

    assert response.status_code == 400


def test_booking_from_a_stale_read_is_rejected_and_seats_never_go_negative(
    app: FastAPI,
) -> None:
    user_id, event_id = seed_user_and_event(app, seats=2)
    with session_factory(app)() as slow, session_factory(app)() as fast:
        stale_event = SqlAlchemyEventRepository(slow).find_by_id(event_id)
        assert stale_event is not None
        assert stale_event.seats_available == 2

        build_service(fast).book_tickets(user_id=user_id, event_id=event_id, tickets=2)

        with pytest.raises(InsufficientSeatsError):
            build_service(slow).book_tickets(user_id=user_id, event_id=event_id, tickets=2)

    assert seats_and_bookings(app, event_id) == (0, 1)


def test_failure_after_taking_seats_rolls_back_seats_and_booking(app: FastAPI) -> None:
    user_id, event_id = seed_user_and_event(app, seats=5)
    with session_factory(app)() as session:
        service = build_service(session, bookings=FailingBookingRepository(session))

        with pytest.raises(InsertFailedError):
            service.book_tickets(user_id=user_id, event_id=event_id, tickets=3)
        session.commit()

    assert seats_and_bookings(app, event_id) == (5, 0)


@pytest.mark.skipif(USES_POSTGRES, reason=SQLITE_ONLY_REASON)
def test_every_connection_waits_for_locks_with_busy_timeout(app: FastAPI) -> None:
    with session_factory(app)() as session:
        timeout = session.scalar(text("PRAGMA busy_timeout"))

    assert timeout == BUSY_TIMEOUT_MILLISECONDS


def test_concurrent_bookings_never_oversell(app: FastAPI) -> None:
    user_id, event_id = seed_user_and_event(app, seats=SEATS)
    barrier = Barrier(THREADS)

    def book_one() -> bool:
        with session_factory(app)() as session:
            barrier.wait()
            try:
                build_service(session).book_tickets(user_id=user_id, event_id=event_id, tickets=1)
            except InsufficientSeatsError:
                return False
            return True

    attempts: list[Callable[[], bool]] = [book_one] * THREADS
    with ThreadPoolExecutor(max_workers=THREADS) as pool:
        results = list(pool.map(lambda attempt: attempt(), attempts))

    assert results.count(True) == SEATS
    assert seats_and_bookings(app, event_id) == (0, SEATS)
