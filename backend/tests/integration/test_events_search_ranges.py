from datetime import UTC, datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests.integration.auth_helpers import admin_headers
from tests.integration.search_helpers import SEARCH_URL, create_event, search_codes


def at(day: int, hour: int = 0, minute: int = 0) -> datetime:
    return datetime(2026, 2, day, hour, minute, tzinfo=UTC)


@pytest.fixture
def headers(client: TestClient, app: FastAPI) -> dict[str, str]:
    admin = admin_headers(client, app)
    create_event(client, admin, "BEFORE", at(9, 23, 59), price_cents=500)
    create_event(client, admin, "FIRST-DAY", at(10, 0, 0), price_cents=1000)
    create_event(client, admin, "MIDDLE", at(11, 12, 0), price_cents=2000)
    create_event(client, admin, "LAST-MINUTE", at(12, 23, 59), price_cents=3000)
    create_event(client, admin, "DAY-AFTER", at(13, 0, 0), price_cents=4000)
    return admin


def test_date_range_includes_both_whole_days(client: TestClient, headers: dict[str, str]) -> None:
    codes = search_codes(client, headers, {"date_from": "2026-02-10", "date_to": "2026-02-12"})

    assert codes == ["FIRST-DAY", "MIDDLE", "LAST-MINUTE"]


def test_date_from_alone_has_no_upper_limit(client: TestClient, headers: dict[str, str]) -> None:
    codes = search_codes(client, headers, {"date_from": "2026-02-12"})

    assert codes == ["LAST-MINUTE", "DAY-AFTER"]


def test_date_to_alone_has_no_lower_limit(client: TestClient, headers: dict[str, str]) -> None:
    codes = search_codes(client, headers, {"date_to": "2026-02-10"})

    assert codes == ["BEFORE", "FIRST-DAY"]


def test_same_date_from_and_date_to_returns_that_day(
    client: TestClient, headers: dict[str, str]
) -> None:
    codes = search_codes(client, headers, {"date_from": "2026-02-11", "date_to": "2026-02-11"})

    assert codes == ["MIDDLE"]


def test_price_range_includes_both_limits(client: TestClient, headers: dict[str, str]) -> None:
    codes = search_codes(client, headers, {"min_price": 1000, "max_price": 3000})

    assert codes == ["FIRST-DAY", "MIDDLE", "LAST-MINUTE"]


def test_same_min_and_max_price_returns_that_exact_price(
    client: TestClient, headers: dict[str, str]
) -> None:
    assert search_codes(client, headers, {"min_price": 2000, "max_price": 2000}) == ["MIDDLE"]


@pytest.mark.parametrize(
    ("params", "expected_text"),
    [
        ({"date_from": "2026-02-12", "date_to": "2026-02-10"}, "date_from"),
        ({"min_price": 3000, "max_price": 1000}, "min_price"),
        ({"min_price": -1}, "min_price"),
        ({"date_from": "12/02/2026"}, "date_from"),
    ],
)
def test_invalid_ranges_are_rejected_with_422(
    client: TestClient, headers: dict[str, str], params: dict[str, str | int], expected_text: str
) -> None:
    response = client.get(SEARCH_URL, params=params, headers=headers)

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"
    assert expected_text in response.json()["message"]
