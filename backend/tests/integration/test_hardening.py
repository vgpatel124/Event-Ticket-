from collections.abc import Iterator

import pytest
from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient

from app.events.repository import SqlAlchemyEventRepository
from tests.integration.auth_helpers import PASSWORD, USER_EMAIL, admin_headers, user_headers
from tests.integration.booking_helpers import EVENTS_URL, create_event, event_payload

FRONTEND_ORIGIN = "http://localhost:5173"
CRASH_URL = "/api/test/crash"


def crash() -> None:
    raise RuntimeError("database password is hunter2")


@pytest.fixture
def crashing_client(app: FastAPI) -> Iterator[TestClient]:
    router = APIRouter()
    router.add_api_route(CRASH_URL, crash, methods=["GET"])
    app.include_router(router)
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


def test_login_with_a_password_over_72_bytes_returns_401(client: TestClient) -> None:
    user_headers(client)

    response = client.post(
        "/api/auth/login", json={"email": USER_EMAIL, "password": PASSWORD + "x" * 80}
    )

    assert response.status_code == 401
    assert response.json()["error"] == "INVALID_CREDENTIALS"


def test_create_event_code_clash_found_only_by_the_database_returns_409(
    client: TestClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    admin = admin_headers(client, app)
    create_event(client, admin, code="JAZZ")
    monkeypatch.setattr(SqlAlchemyEventRepository, "find_by_code", lambda self, code: None)

    response = client.post(EVENTS_URL, json=event_payload(code="JAZZ"), headers=admin)

    assert response.status_code == 409
    assert response.json()["error"] == "DUPLICATE_EVENT_CODE"


def test_update_event_code_clash_found_only_by_the_database_returns_409(
    client: TestClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    admin = admin_headers(client, app)
    create_event(client, admin, code="ROCK")
    event_id = create_event(client, admin, code="JAZZ")
    monkeypatch.setattr(SqlAlchemyEventRepository, "find_by_code", lambda self, code: None)

    response = client.put(
        f"{EVENTS_URL}/{event_id}", json=event_payload(code="ROCK"), headers=admin
    )

    assert response.status_code == 409
    assert response.json()["error"] == "DUPLICATE_EVENT_CODE"
    assert client.get(f"{EVENTS_URL}/{event_id}", headers=admin).json()["code"] == "JAZZ"


def test_unknown_url_uses_the_error_body(client: TestClient) -> None:
    response = client.get("/api/nothing-here")

    assert response.status_code == 404
    assert response.json() == {"error": "NOT_FOUND", "message": "Not Found"}


def test_wrong_method_uses_the_error_body(client: TestClient) -> None:
    response = client.patch("/api/health")

    assert response.status_code == 405
    assert response.json() == {"error": "METHOD_NOT_ALLOWED", "message": "Method Not Allowed"}


def test_unexpected_error_returns_500_without_internal_details(
    crashing_client: TestClient,
) -> None:
    response = crashing_client.get(CRASH_URL)

    assert response.status_code == 500
    assert response.json() == {
        "error": "INTERNAL_ERROR",
        "message": "Something went wrong. Please try again later.",
    }


def test_cors_allows_the_configured_frontend_origin(client: TestClient) -> None:
    response = client.options(
        EVENTS_URL,
        headers={"Origin": FRONTEND_ORIGIN, "Access-Control-Request-Method": "GET"},
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == FRONTEND_ORIGIN


def test_cors_ignores_other_origins(client: TestClient) -> None:
    response = client.get("/api/health", headers={"Origin": "https://evil.example"})

    assert "access-control-allow-origin" not in response.headers
