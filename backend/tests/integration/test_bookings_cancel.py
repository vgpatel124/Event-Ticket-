from datetime import timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.bookings.repository import SqlAlchemyBookingRepository
from app.core.clock import FixedClock
from app.domain.errors import BookingAlreadyCancelledError
from tests.conftest import TEST_NOW
from tests.integration.auth_helpers import (
    PASSWORD,
    USER_EMAIL,
    admin_headers,
    bearer,
    user_headers,
)
from tests.integration.booking_helpers import EVENTS_URL, book_url, create_event, seats_left
from tests.integration.booking_world import (
    build_service,
    seats_and_bookings,
    seed_user_and_event,
    session_factory,
)


def cancel_url(booking_id: int) -> str:
    return f"/api/bookings/{booking_id}/cancel"


def book(client: TestClient, headers: dict[str, str], event_id: int, tickets: int) -> int:
    response = client.post(book_url(event_id), json={"tickets": tickets}, headers=headers)
    assert response.status_code == 201
    booking_id: int = response.json()["id"]
    return booking_id


def test_owner_cancels_and_seats_return(
    client: TestClient, app: FastAPI, clock: FixedClock
) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, seats_available=10)
    headers = user_headers(client)
    booking_id = book(client, headers, event_id, 4)
    clock.moment = TEST_NOW + timedelta(minutes=30)

    response = client.post(cancel_url(booking_id), headers=headers)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert response.json()["cancelled_at"] == "2026-01-15T12:30:00Z"
    assert seats_left(client, admin, event_id) == 10


def test_another_user_gets_403_and_seats_stay(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, seats_available=10)
    booking_id = book(client, user_headers(client), event_id, 4)
    client.post(
        "/api/auth/register",
        json={"name": "Eve", "email": "eve@example.com", "password": PASSWORD},
    )

    response = client.post(cancel_url(booking_id), headers=bearer(client, "eve@example.com"))

    assert response.status_code == 403
    assert response.json()["error"] == "NOT_BOOKING_OWNER"
    assert seats_left(client, admin, event_id) == 6


def test_cancelling_after_the_event_started_returns_400(
    client: TestClient, app: FastAPI, clock: FixedClock
) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, seats_available=10)
    headers = user_headers(client)
    booking_id = book(client, headers, event_id, 4)
    clock.moment = TEST_NOW + timedelta(days=6)

    response = client.post(cancel_url(booking_id), headers=bearer(client, USER_EMAIL))

    assert response.status_code == 400
    assert response.json()["error"] == "EVENT_ALREADY_STARTED"
    assert seats_left(client, bearer(client, USER_EMAIL), event_id) == 6


def test_cancelling_twice_returns_409_and_seats_come_back_once(
    client: TestClient, app: FastAPI
) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, seats_available=10)
    headers = user_headers(client)
    booking_id = book(client, headers, event_id, 4)
    client.post(cancel_url(booking_id), headers=headers)

    response = client.post(cancel_url(booking_id), headers=headers)

    assert response.status_code == 409
    assert response.json()["error"] == "BOOKING_ALREADY_CANCELLED"
    assert seats_left(client, admin, event_id) == 10


def test_cancel_from_a_stale_read_returns_the_seats_only_once(app: FastAPI) -> None:
    user_id, event_id = seed_user_and_event(app, seats=10)
    with session_factory(app)() as setup:
        booking = build_service(setup).book_tickets(user_id=user_id, event_id=event_id, tickets=4)
    with session_factory(app)() as slow, session_factory(app)() as fast:
        stale = SqlAlchemyBookingRepository(slow).find_by_id(booking.id)
        assert stale is not None

        build_service(fast).cancel_booking(user_id=user_id, booking_id=booking.id)

        with pytest.raises(BookingAlreadyCancelledError):
            build_service(slow).cancel_booking(user_id=user_id, booking_id=booking.id)

    assert seats_and_bookings(app, event_id) == (10, 1)


def test_cancelling_an_unknown_booking_returns_404(client: TestClient) -> None:
    response = client.post(cancel_url(999), headers=user_headers(client))

    assert response.status_code == 404
    assert response.json()["error"] == "BOOKING_NOT_FOUND"


def test_cancel_requires_a_token(client: TestClient) -> None:
    assert client.post(cancel_url(1)).status_code == 401


def test_deleting_an_event_with_confirmed_bookings_returns_409(
    client: TestClient, app: FastAPI
) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin)
    book(client, user_headers(client), event_id, 1)

    response = client.delete(f"{EVENTS_URL}/{event_id}", headers=admin)

    assert response.status_code == 409
    assert response.json() == {
        "error": "EVENT_HAS_BOOKINGS",
        "message": "This event has confirmed bookings and cannot be deleted.",
    }
    assert client.get(f"{EVENTS_URL}/{event_id}", headers=admin).status_code == 200


def test_event_with_only_cancelled_bookings_is_archived_and_history_kept(
    client: TestClient, app: FastAPI
) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, name="Jazz Night")
    headers = user_headers(client)
    booking_id = book(client, headers, event_id, 2)
    client.post(cancel_url(booking_id), headers=headers)

    response = client.delete(f"{EVENTS_URL}/{event_id}", headers=admin)

    assert response.status_code == 204
    history = client.get("/api/bookings/me", headers=headers).json()
    assert [(item["id"], item["status"], item["event"]["name"]) for item in history] == [
        (booking_id, "cancelled", "Jazz Night")
    ]
