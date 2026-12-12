from datetime import datetime

from fastapi.testclient import TestClient

EVENTS_URL = "/api/events"
SEARCH_URL = "/api/events/search"


def create_event(
    client: TestClient,
    headers: dict[str, str],
    code: str,
    starts_at: datetime,
    name: str = "Event",
    venue: str = "Hall",
    category: str = "concert",
    price_cents: int = 2500,
) -> int:
    response = client.post(
        EVENTS_URL,
        json={
            "code": code,
            "name": name,
            "venue": venue,
            "category": category,
            "starts_at": starts_at.isoformat(),
            "ticket_price_cents": price_cents,
            "seats_available": 100,
        },
        headers=headers,
    )
    assert response.status_code == 201
    event_id: int = response.json()["id"]
    return event_id


def search_codes(
    client: TestClient, headers: dict[str, str], params: dict[str, str | int]
) -> list[str]:
    response = client.get(SEARCH_URL, params=params, headers=headers)
    assert response.status_code == 200
    return [event["code"] for event in response.json()]
