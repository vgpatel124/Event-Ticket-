from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import Booking
from tests.conftest import TEST_NOW
from tests.integration.auth_helpers import admin_headers, user_headers
from tests.integration.booking_helpers import (
    EVENTS_URL,
    PRICE_CENTS,
    book_url,
    create_event,
    event_payload,
    seats_left,
)


def stored_bookings(app: FastAPI) -> list[Booking]:
    session_factory: sessionmaker[Session] = app.state.session_factory
    with session_factory() as session:
        return list(session.scalars(select(Booking)))


def test_booking_returns_201_with_the_booking_record(client: TestClient, app: FastAPI) -> None:
    event_id = create_event(client, admin_headers(client, app))

    response = client.post(book_url(event_id), json={"tickets": 3}, headers=user_headers(client))

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["event_id"] == event_id
    assert body["tickets"] == 3
    assert body["unit_price_cents"] == PRICE_CENTS
    assert body["total_price_cents"] == 3 * PRICE_CENTS
    assert body["status"] == "confirmed"
    assert body["booked_at"] == TEST_NOW.isoformat().replace("+00:00", "Z")
    assert body["cancelled_at"] is None


def test_booking_decreases_seats_available(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, seats_available=10)

    client.post(book_url(event_id), json={"tickets": 4}, headers=user_headers(client))

    assert seats_left(client, admin, event_id) == 6


def test_booking_is_stored_for_the_logged_in_user(client: TestClient, app: FastAPI) -> None:
    event_id = create_event(client, admin_headers(client, app))
    headers = user_headers(client)
    user_id = client.get("/api/auth/me", headers=headers).json()["id"]

    client.post(book_url(event_id), json={"tickets": 2}, headers=headers)

    bookings = stored_bookings(app)
    assert [(booking.user_id, booking.event_id, booking.tickets) for booking in bookings] == [
        (user_id, event_id, 2)
    ]


def test_price_change_after_booking_keeps_the_stored_total(
    client: TestClient, app: FastAPI
) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin)
    client.post(book_url(event_id), json={"tickets": 2}, headers=user_headers(client))

    client.put(
        f"{EVENTS_URL}/{event_id}", json=event_payload(ticket_price_cents=9900), headers=admin
    )

    prices = [
        (booking.unit_price_cents, booking.total_price_cents) for booking in stored_bookings(app)
    ]
    assert prices == [(PRICE_CENTS, 2 * PRICE_CENTS)]


def test_booking_requires_a_token(client: TestClient, app: FastAPI) -> None:
    event_id = create_event(client, admin_headers(client, app))

    response = client.post(book_url(event_id), json={"tickets": 1})

    assert response.status_code == 401
