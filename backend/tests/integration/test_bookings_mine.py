from datetime import timedelta

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.clock import FixedClock
from tests.conftest import TEST_NOW
from tests.integration.auth_helpers import PASSWORD, admin_headers, bearer, user_headers
from tests.integration.booking_helpers import book_url, create_event

MY_BOOKINGS_URL = "/api/bookings/me"


def other_user_headers(client: TestClient) -> dict[str, str]:
    client.post(
        "/api/auth/register",
        json={"name": "Grace", "email": "other@example.com", "password": PASSWORD},
    )
    return bearer(client, "other@example.com")


def test_my_bookings_lists_only_my_bookings_newest_first(
    client: TestClient, app: FastAPI, clock: FixedClock
) -> None:
    admin = admin_headers(client, app)
    jazz = create_event(client, admin, code="JAZZ", name="Jazz Night")
    rock = create_event(client, admin, code="ROCK", name="Rock Night")
    mine = user_headers(client)
    theirs = other_user_headers(client)
    first = client.post(book_url(jazz), json={"tickets": 1}, headers=mine).json()["id"]
    clock.moment = TEST_NOW + timedelta(minutes=1)
    client.post(book_url(jazz), json={"tickets": 3}, headers=theirs)
    clock.moment = TEST_NOW + timedelta(minutes=2)
    latest = client.post(book_url(rock), json={"tickets": 2}, headers=mine).json()["id"]

    response = client.get(MY_BOOKINGS_URL, headers=mine)

    assert response.status_code == 200
    assert [booking["id"] for booking in response.json()] == [latest, first]


def test_my_bookings_include_an_event_summary(client: TestClient, app: FastAPI) -> None:
    event_id = create_event(client, admin_headers(client, app), name="Jazz Night")
    headers = user_headers(client)
    client.post(book_url(event_id), json={"tickets": 2}, headers=headers)

    bookings = client.get(MY_BOOKINGS_URL, headers=headers).json()

    assert len(bookings) == 1
    booking = bookings[0]
    assert booking["tickets"] == 2
    assert booking["status"] == "confirmed"
    assert booking["event"] == {
        "id": event_id,
        "code": "JAZZ-2026",
        "name": "Jazz Night",
        "venue": "Blue Note",
        "category": "concert",
        "starts_at": (TEST_NOW + timedelta(days=5)).isoformat().replace("+00:00", "Z"),
    }


def test_my_bookings_is_empty_without_bookings(client: TestClient) -> None:
    response = client.get(MY_BOOKINGS_URL, headers=user_headers(client))

    assert response.status_code == 200
    assert response.json() == []


def test_my_bookings_requires_a_token(client: TestClient) -> None:
    assert client.get(MY_BOOKINGS_URL).status_code == 401
