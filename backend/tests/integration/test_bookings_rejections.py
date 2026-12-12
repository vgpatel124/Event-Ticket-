import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests.integration.auth_helpers import admin_headers, user_headers
from tests.integration.booking_helpers import EVENTS_URL, book_url, create_event, seats_left


@pytest.mark.parametrize("tickets", [0, -1, 2.5, "2", "abc", None])
def test_invalid_ticket_counts_return_422_and_keep_seats(
    client: TestClient, app: FastAPI, tickets: object
) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, seats_available=10)

    response = client.post(
        book_url(event_id), json={"tickets": tickets}, headers=user_headers(client)
    )

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"
    assert "tickets" in response.json()["message"]
    assert seats_left(client, admin, event_id) == 10


def test_missing_tickets_returns_422(client: TestClient, app: FastAPI) -> None:
    event_id = create_event(client, admin_headers(client, app))

    response = client.post(book_url(event_id), json={}, headers=user_headers(client))

    assert response.status_code == 422


def test_more_tickets_than_seats_returns_409_and_keeps_seats(
    client: TestClient, app: FastAPI
) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, seats_available=3)

    response = client.post(book_url(event_id), json={"tickets": 4}, headers=user_headers(client))

    assert response.status_code == 409
    assert response.json()["error"] == "INSUFFICIENT_SEATS"
    assert seats_left(client, admin, event_id) == 3


def test_sold_out_event_returns_409_with_a_sold_out_message(
    client: TestClient, app: FastAPI
) -> None:
    event_id = create_event(client, admin_headers(client, app), seats_available=0)

    response = client.post(book_url(event_id), json={"tickets": 1}, headers=user_headers(client))

    assert response.status_code == 409
    assert response.json()["error"] == "INSUFFICIENT_SEATS"
    assert "sold out" in response.json()["message"]


def test_unknown_event_returns_404(client: TestClient) -> None:
    response = client.post(book_url(999), json={"tickets": 1}, headers=user_headers(client))

    assert response.status_code == 404
    assert response.json()["error"] == "EVENT_NOT_FOUND"


def test_archived_event_returns_404(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin)
    client.delete(f"{EVENTS_URL}/{event_id}", headers=admin)

    response = client.post(book_url(event_id), json={"tickets": 1}, headers=user_headers(client))

    assert response.status_code == 404
