from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests.integration.auth_helpers import admin_headers, user_headers

EVENTS_URL = "/api/events"


def event_payload(**overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "code": "JAZZ-2026",
        "name": "Jazz Night",
        "venue": "Blue Note",
        "category": "concert",
        "starts_at": "2026-03-01T19:30:00Z",
        "ticket_price_cents": 2500,
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


def create_event(client: TestClient, headers: dict[str, str], **overrides: Any) -> int:
    response = client.post(EVENTS_URL, json=event_payload(**overrides), headers=headers)
    event_id: int = response.json()["id"]
    return event_id


def test_admin_updates_an_event(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin)
    changes = event_payload(name="Late Jazz", category="theatre", ticket_price_cents=3000)

    response = client.put(f"{EVENTS_URL}/{event_id}", json=changes, headers=admin)

    assert response.status_code == 200
    assert response.json()["name"] == "Late Jazz"
    assert response.json()["category"] == "theatre"
    assert response.json()["ticket_price_cents"] == 3000
    stored = client.get(f"{EVENTS_URL}/{event_id}", headers=admin).json()
    assert stored == response.json()


def test_update_keeps_the_event_own_code(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin)

    response = client.put(
        f"{EVENTS_URL}/{event_id}", json=event_payload(venue="Ronnie's"), headers=admin
    )

    assert response.status_code == 200
    assert response.json()["code"] == "JAZZ-2026"


def test_update_to_a_code_used_by_another_event_returns_409(
    client: TestClient, app: FastAPI
) -> None:
    admin = admin_headers(client, app)
    create_event(client, admin, code="ROCK-2026")
    event_id = create_event(client, admin)

    response = client.put(
        f"{EVENTS_URL}/{event_id}", json=event_payload(code="ROCK-2026"), headers=admin
    )

    assert response.status_code == 409
    assert response.json()["error"] == "DUPLICATE_EVENT_CODE"


def test_update_unknown_event_returns_404(client: TestClient, app: FastAPI) -> None:
    response = client.put(
        f"{EVENTS_URL}/999", json=event_payload(), headers=admin_headers(client, app)
    )

    assert response.status_code == 404
    assert response.json()["error"] == "EVENT_NOT_FOUND"


def test_normal_user_cannot_update_an_event(client: TestClient, app: FastAPI) -> None:
    event_id = create_event(client, admin_headers(client, app))

    response = client.put(
        f"{EVENTS_URL}/{event_id}", json=event_payload(name="Hacked"), headers=user_headers(client)
    )

    assert response.status_code == 403
    assert response.json()["error"] == "ADMIN_REQUIRED"


def test_update_without_a_token_returns_401(client: TestClient) -> None:
    response = client.put(f"{EVENTS_URL}/1", json=event_payload())

    assert response.status_code == 401


def test_update_with_invalid_input_returns_422(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin)

    response = client.put(
        f"{EVENTS_URL}/{event_id}", json=event_payload(seats_available=-5), headers=admin
    )

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"
