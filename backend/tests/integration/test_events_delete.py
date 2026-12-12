from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import Event
from tests.conftest import TEST_NOW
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


def create_event(client: TestClient, headers: dict[str, str]) -> int:
    response = client.post(EVENTS_URL, json=event_payload(), headers=headers)
    event_id: int = response.json()["id"]
    return event_id


def load_event(app: FastAPI, event_id: int) -> Event | None:
    session_factory: sessionmaker[Session] = app.state.session_factory
    with session_factory() as session:
        return session.get(Event, event_id)


def test_admin_deletes_an_event_with_204_and_the_row_is_kept(
    client: TestClient, app: FastAPI
) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin)

    response = client.delete(f"{EVENTS_URL}/{event_id}", headers=admin)

    assert response.status_code == 204
    assert response.content == b""
    stored = load_event(app, event_id)
    assert stored is not None
    assert stored.deleted_at == TEST_NOW


def test_deleted_event_is_hidden_from_list_get_and_update(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin)
    client.delete(f"{EVENTS_URL}/{event_id}", headers=admin)

    listed = client.get(EVENTS_URL, headers=admin)
    fetched = client.get(f"{EVENTS_URL}/{event_id}", headers=admin)
    updated = client.put(f"{EVENTS_URL}/{event_id}", json=event_payload(), headers=admin)

    assert listed.json() == []
    assert fetched.status_code == 404
    assert updated.status_code == 404


def test_deleting_an_already_deleted_event_returns_404(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin)
    client.delete(f"{EVENTS_URL}/{event_id}", headers=admin)

    response = client.delete(f"{EVENTS_URL}/{event_id}", headers=admin)

    assert response.status_code == 404
    assert response.json()["error"] == "EVENT_NOT_FOUND"


def test_deleting_an_unknown_event_returns_404(client: TestClient, app: FastAPI) -> None:
    response = client.delete(f"{EVENTS_URL}/999", headers=admin_headers(client, app))

    assert response.status_code == 404


def test_deleted_event_code_cannot_be_reused(client: TestClient, app: FastAPI) -> None:
    admin = admin_headers(client, app)
    event_id = create_event(client, admin)
    client.delete(f"{EVENTS_URL}/{event_id}", headers=admin)

    response = client.post(EVENTS_URL, json=event_payload(), headers=admin)

    assert response.status_code == 409
    assert response.json()["error"] == "DUPLICATE_EVENT_CODE"


def test_normal_user_cannot_delete_an_event(client: TestClient, app: FastAPI) -> None:
    event_id = create_event(client, admin_headers(client, app))

    response = client.delete(f"{EVENTS_URL}/{event_id}", headers=user_headers(client))

    assert response.status_code == 403
    assert load_event(app, event_id) is not None


def test_delete_without_a_token_returns_401(client: TestClient) -> None:
    response = client.delete(f"{EVENTS_URL}/1")

    assert response.status_code == 401
