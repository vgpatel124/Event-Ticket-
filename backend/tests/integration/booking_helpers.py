from datetime import timedelta
from typing import Any

from fastapi.testclient import TestClient

from tests.conftest import TEST_NOW

EVENTS_URL = "/api/events"
PRICE_CENTS = 2500


def event_payload(**overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "code": "JAZZ-2026",
        "name": "Jazz Night",
        "venue": "Blue Note",
        "category": "concert",
        "starts_at": (TEST_NOW + timedelta(days=5)).isoformat(),
        "ticket_price_cents": PRICE_CENTS,
        "seats_available": 10,
    }
    payload.update(overrides)
    return payload


def create_event(client: TestClient, admin: dict[str, str], **overrides: Any) -> int:
    response = client.post(EVENTS_URL, json=event_payload(**overrides), headers=admin)
    assert response.status_code == 201
    event_id: int = response.json()["id"]
    return event_id


def book_url(event_id: int) -> str:
    return f"{EVENTS_URL}/{event_id}/book"


def seats_left(client: TestClient, headers: dict[str, str], event_id: int) -> int:
    seats: int = client.get(f"{EVENTS_URL}/{event_id}", headers=headers).json()["seats_available"]
    return seats
