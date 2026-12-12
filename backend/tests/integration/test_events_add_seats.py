import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests.integration.auth_helpers import admin_headers, user_headers
from tests.integration.booking_helpers import EVENTS_URL, create_event, seats_left


def add_seats_url(event_id: int) -> str:
    return f"{EVENTS_URL}/{event_id}/add-seats"


def test_admin_adds_seats(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, seats_available=10)

    response = client.post(add_seats_url(event_id), json={"seats": 15}, headers=admin)

    assert response.status_code == 200
    assert response.json()["seats_available"] == 25
    assert seats_left(client, admin, event_id) == 25


def test_normal_user_cannot_add_seats(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, seats_available=10)

    response = client.post(add_seats_url(event_id), json={"seats": 5}, headers=user_headers(client))

    assert response.status_code == 403
    assert seats_left(client, admin, event_id) == 10


def test_add_seats_requires_a_token(client: TestClient, app: FastAPI) -> None:
    event_id = create_event(client, admin_headers(client, app))

    response = client.post(add_seats_url(event_id), json={"seats": 5})

    assert response.status_code == 401


@pytest.mark.parametrize("seats", [0, -2, 1.5, "3", None])
def test_add_seats_rejects_anything_but_a_positive_whole_number(
    client: TestClient, app: FastAPI, seats: object
) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin, seats_available=10)

    response = client.post(add_seats_url(event_id), json={"seats": seats}, headers=admin)

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"
    assert seats_left(client, admin, event_id) == 10


def test_add_seats_to_an_unknown_event_returns_404(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)

    response = client.post(add_seats_url(999), json={"seats": 5}, headers=admin)

    assert response.status_code == 404
