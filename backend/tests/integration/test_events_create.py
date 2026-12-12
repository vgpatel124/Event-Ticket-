from typing import Any

import pytest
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


def test_admin_creates_an_event_and_gets_201_with_every_field(
    client: TestClient, app: FastAPI
) -> None:
    response = client.post(EVENTS_URL, json=event_payload(), headers=admin_headers(client, app))

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["code"] == "JAZZ-2026"
    assert body["name"] == "Jazz Night"
    assert body["venue"] == "Blue Note"
    assert body["category"] == "concert"
    assert body["starts_at"] == "2026-03-01T19:30:00Z"
    assert body["ticket_price_cents"] == 2500
    assert body["seats_available"] == 100


def test_create_event_stores_starts_at_in_utc(client: TestClient, app: FastAPI) -> None:
    payload = event_payload(starts_at="2026-03-01T21:30:00+02:00")

    response = client.post(EVENTS_URL, json=payload, headers=admin_headers(client, app))

    assert response.status_code == 201
    assert response.json()["starts_at"] == "2026-03-01T19:30:00Z"


def test_normal_user_cannot_create_an_event(client: TestClient) -> None:
    response = client.post(EVENTS_URL, json=event_payload(), headers=user_headers(client))

    assert response.status_code == 403
    assert response.json()["error"] == "ADMIN_REQUIRED"


def test_create_event_without_a_token_returns_401(client: TestClient) -> None:
    response = client.post(EVENTS_URL, json=event_payload())

    assert response.status_code == 401
    assert response.json()["error"] == "INVALID_TOKEN"


def test_create_event_with_an_existing_code_returns_409(client: TestClient, app: FastAPI) -> None:
    headers = admin_headers(client, app)
    client.post(EVENTS_URL, json=event_payload(), headers=headers)

    response = client.post(EVENTS_URL, json=event_payload(name="Another Night"), headers=headers)

    assert response.status_code == 409
    assert response.json() == {
        "error": "DUPLICATE_EVENT_CODE",
        "message": "An event with this code already exists.",
    }


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("ticket_price_cents", -1),
        ("seats_available", -1),
        ("name", "   "),
        ("venue", ""),
        ("code", ""),
        ("category", "opera"),
        ("starts_at", "2026-03-01T19:30:00"),
        ("starts_at", "not-a-date"),
    ],
)
def test_create_event_rejects_invalid_input_with_422(
    client: TestClient, app: FastAPI, field: str, value: object
) -> None:
    response = client.post(
        EVENTS_URL, json=event_payload(**{field: value}), headers=admin_headers(client, app)
    )

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"
    assert field in response.json()["message"]
