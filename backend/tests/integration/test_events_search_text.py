from datetime import timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests.conftest import TEST_NOW
from tests.integration.auth_helpers import admin_headers
from tests.integration.search_helpers import create_event, search_codes

IN_FIVE_DAYS = TEST_NOW + timedelta(days=5)


@pytest.fixture
def headers(client: TestClient, app: FastAPI) -> dict[str, str]:
    admin = admin_headers(client, app)
    create_event(client, admin, "JAZZ", IN_FIVE_DAYS, "Late Night Jazz", "Blue Note", "concert")
    create_event(
        client, admin, "PYCON", IN_FIVE_DAYS, "PyCon Europe", "Dublin Centre", "conference"
    )
    create_event(client, admin, "FINAL", IN_FIVE_DAYS, "Cup Final", "Wembley Stadium", "sports")
    return admin


def test_search_by_name_ignores_case_and_matches_part_of_the_name(
    client: TestClient, headers: dict[str, str]
) -> None:
    assert search_codes(client, headers, {"name": "JAZZ"}) == ["JAZZ"]
    assert search_codes(client, headers, {"name": "con eur"}) == ["PYCON"]


def test_search_by_venue_ignores_case_and_matches_part_of_the_venue(
    client: TestClient, headers: dict[str, str]
) -> None:
    assert search_codes(client, headers, {"venue": "STADIUM"}) == ["FINAL"]


def test_search_by_category_returns_only_that_category(
    client: TestClient, headers: dict[str, str]
) -> None:
    assert search_codes(client, headers, {"category": "conference"}) == ["PYCON"]


def test_search_treats_percent_and_underscore_as_plain_text(
    client: TestClient, headers: dict[str, str]
) -> None:
    assert search_codes(client, headers, {"name": "%"}) == []
    assert search_codes(client, headers, {"name": "_"}) == []


def test_search_rejects_an_unknown_category_with_422(
    client: TestClient, headers: dict[str, str]
) -> None:
    response = client.get("/api/events/search", params={"category": "opera"}, headers=headers)

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"
    assert "category" in response.json()["message"]
