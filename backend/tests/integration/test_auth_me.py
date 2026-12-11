from datetime import timedelta

from fastapi.testclient import TestClient

from app.core.clock import FixedClock
from tests.conftest import TEST_NOW

REGISTER_URL = "/api/auth/register"
LOGIN_URL = "/api/auth/login"
ME_URL = "/api/auth/me"
PASSWORD = "correct-horse"


def register_and_login(client: TestClient) -> str:
    client.post(
        REGISTER_URL,
        json={"name": "Ada Lovelace", "email": "ada@example.com", "password": PASSWORD},
    )
    response = client.post(LOGIN_URL, json={"email": "ada@example.com", "password": PASSWORD})
    token: str = response.json()["access_token"]
    return token


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def assert_invalid_token(response_status: int, body: dict[str, str], challenge: str | None) -> None:
    assert response_status == 401
    assert body["error"] == "INVALID_TOKEN"
    assert challenge == "Bearer"


def test_me_returns_the_current_user_for_a_valid_token(client: TestClient) -> None:
    token = register_and_login(client)

    response = client.get(ME_URL, headers=bearer(token))

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "ada@example.com"
    assert body["name"] == "Ada Lovelace"
    assert body["role"] == "user"
    assert "password_hash" not in body


def test_me_rejects_a_request_without_a_token(client: TestClient) -> None:
    response = client.get(ME_URL)

    assert_invalid_token(
        response.status_code, response.json(), response.headers.get("www-authenticate")
    )


def test_me_rejects_a_non_bearer_authorization_header(client: TestClient) -> None:
    response = client.get(ME_URL, headers={"Authorization": "Basic YWRhOnNlY3JldA=="})

    assert_invalid_token(
        response.status_code, response.json(), response.headers.get("www-authenticate")
    )


def test_me_rejects_a_tampered_token(client: TestClient) -> None:
    token = register_and_login(client)
    tampered = token[:-2] + ("AA" if not token.endswith("AA") else "BB")

    response = client.get(ME_URL, headers=bearer(tampered))

    assert_invalid_token(
        response.status_code, response.json(), response.headers.get("www-authenticate")
    )


def test_me_rejects_an_expired_token(client: TestClient, clock: FixedClock) -> None:
    token = register_and_login(client)
    clock.moment = TEST_NOW + timedelta(hours=2)

    response = client.get(ME_URL, headers=bearer(token))

    assert_invalid_token(
        response.status_code, response.json(), response.headers.get("www-authenticate")
    )
