from datetime import timedelta

from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests.conftest import TEST_NOW
from tests.integration.auth_helpers import admin_headers, user_headers

EVENTS_URL = "/api/events"
EVENT_FIELDS = {
    "id",
    "code",
    "name",
    "venue",
    "category",
    "starts_at",
    "ticket_price_cents",
    "seats_available",
}


def create_event(
    client: TestClient, headers: dict[str, str], code: str, starts_in: timedelta
) -> int:
    response = client.post(
        EVENTS_URL,
        json={
            "code": code,
            "name": f"Event {code}",
            "venue": "Blue Note",
            "category": "concert",
            "starts_at": (TEST_NOW + starts_in).isoformat(),
            "ticket_price_cents": 2500,
            "seats_available": 100,
        },
        headers=headers,
    )
    event_id: int = response.json()["id"]
    return event_id


def test_list_events_returns_upcoming_events_soonest_first(
    client: TestClient, app: FastAPI
) -> None:
    admin = admin_headers(client, app)
    create_event(client, admin, "LATER", timedelta(days=9))
    create_event(client, admin, "PAST", timedelta(days=-1))
    create_event(client, admin, "SOON", timedelta(hours=1))

    response = client.get(EVENTS_URL, headers=user_headers(client))

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["SOON", "LATER"]
    assert all(set(event) == EVENT_FIELDS for event in response.json())


def test_list_events_returns_an_empty_list_when_nothing_is_upcoming(
    client: TestClient,
) -> None:
    response = client.get(EVENTS_URL, headers=user_headers(client))

    assert response.status_code == 200
    assert response.json() == []


def test_list_events_requires_a_token(client: TestClient) -> None:
    response = client.get(EVENTS_URL)

    assert response.status_code == 401
    assert response.json()["error"] == "INVALID_TOKEN"


def test_get_event_returns_one_event_with_every_field(client: TestClient, app: FastAPI) -> None:
    event_id = create_event(client, admin_headers(client, app), "JAZZ", timedelta(days=3))

    response = client.get(f"{EVENTS_URL}/{event_id}", headers=user_headers(client))

    assert response.status_code == 200
    assert set(response.json()) == EVENT_FIELDS
    assert response.json()["code"] == "JAZZ"


def test_get_event_returns_404_for_an_unknown_id(client: TestClient) -> None:
    response = client.get(f"{EVENTS_URL}/999", headers=user_headers(client))

    assert response.status_code == 404
    assert response.json() == {"error": "EVENT_NOT_FOUND", "message": "Event not found."}


def test_get_event_requires_a_token(client: TestClient) -> None:
    response = client.get(f"{EVENTS_URL}/1")

    assert response.status_code == 401
