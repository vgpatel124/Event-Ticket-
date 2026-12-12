from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests.conftest import TEST_NOW
from tests.integration.auth_helpers import admin_headers, user_headers
from tests.integration.search_helpers import EVENTS_URL, SEARCH_URL, create_event, search_codes

FEB_10 = datetime(2026, 2, 10, 19, 0, tzinfo=UTC)
FEB_20 = datetime(2026, 2, 20, 19, 0, tzinfo=UTC)


@pytest.fixture
def headers(client: TestClient, app: FastAPI) -> dict[str, str]:
    admin = admin_headers(client, app)
    create_event(client, admin, "JAZZ-CHEAP", FEB_10, "Jazz Club", "Blue Note", "concert", 1500)
    create_event(client, admin, "JAZZ-GALA", FEB_20, "Jazz Gala", "Royal Hall", "concert", 9000)
    create_event(client, admin, "JAZZ-TALK", FEB_10, "Jazz History", "Blue Note", "conference", 0)
    create_event(client, admin, "PAST-JAZZ", TEST_NOW - timedelta(days=1), "Jazz Past")
    return admin


def test_filters_combine_with_and(client: TestClient, headers: dict[str, str]) -> None:
    params: dict[str, str | int] = {
        "name": "jazz",
        "venue": "blue",
        "category": "concert",
        "date_from": "2026-02-01",
        "date_to": "2026-02-15",
        "min_price": 1000,
        "max_price": 2000,
    }

    assert search_codes(client, headers, params) == ["JAZZ-CHEAP"]


def test_no_params_return_all_upcoming_events(client: TestClient, headers: dict[str, str]) -> None:
    assert search_codes(client, headers, {}) == ["JAZZ-CHEAP", "JAZZ-TALK", "JAZZ-GALA"]


def test_empty_params_are_ignored(client: TestClient, headers: dict[str, str]) -> None:
    params: dict[str, str | int] = {
        "name": "",
        "venue": " ",
        "category": "",
        "date_from": "",
        "date_to": "",
        "min_price": "",
        "max_price": "",
    }

    assert search_codes(client, headers, params) == ["JAZZ-CHEAP", "JAZZ-TALK", "JAZZ-GALA"]


def test_no_matches_returns_an_empty_list(client: TestClient, headers: dict[str, str]) -> None:
    assert search_codes(client, headers, {"name": "opera"}) == []


def test_past_events_never_appear(client: TestClient, headers: dict[str, str]) -> None:
    assert "PAST-JAZZ" not in search_codes(client, headers, {"name": "past"})


def test_archived_events_never_appear(client: TestClient, headers: dict[str, str]) -> None:
    gala_id = next(
        event["id"]
        for event in client.get(EVENTS_URL, headers=headers).json()
        if event["code"] == "JAZZ-GALA"
    )
    client.delete(f"{EVENTS_URL}/{gala_id}", headers=headers)

    assert search_codes(client, headers, {"name": "gala"}) == []


def test_search_route_is_not_captured_by_the_event_id_route(
    client: TestClient, headers: dict[str, str]
) -> None:
    response = client.get(SEARCH_URL, headers=headers)

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_normal_user_can_search(client: TestClient, headers: dict[str, str]) -> None:
    assert search_codes(client, user_headers(client), {"name": "talk"}) == []
    assert search_codes(client, user_headers(client), {"name": "history"}) == ["JAZZ-TALK"]


def test_search_requires_a_token(client: TestClient) -> None:
    response = client.get(SEARCH_URL, params={"name": "jazz"})

    assert response.status_code == 401
    assert response.json()["error"] == "INVALID_TOKEN"
