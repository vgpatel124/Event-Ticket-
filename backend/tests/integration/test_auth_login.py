from datetime import timedelta

import jwt
from fastapi.testclient import TestClient

from app.core.config import Settings
from tests.conftest import TEST_JWT_SECRET, TEST_NOW

REGISTER_URL = "/api/auth/register"
LOGIN_URL = "/api/auth/login"
PASSWORD = "correct-horse"


def register_ada(client: TestClient) -> int:
    response = client.post(
        REGISTER_URL,
        json={"name": "Ada Lovelace", "email": "ada@example.com", "password": PASSWORD},
    )
    user_id: int = response.json()["id"]
    return user_id


def decode(token: str) -> dict[str, object]:
    return jwt.decode(token, TEST_JWT_SECRET, algorithms=["HS256"], options={"verify_exp": False})


def test_login_returns_a_bearer_token_and_the_user(client: TestClient) -> None:
    user_id = register_ada(client)

    response = client.post(LOGIN_URL, json={"email": "ada@example.com", "password": PASSWORD})

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["user"] == {
        "id": user_id,
        "name": "Ada Lovelace",
        "email": "ada@example.com",
        "role": "user",
    }
    claims = decode(body["access_token"])
    assert claims["sub"] == str(user_id)
    assert claims["role"] == "user"


def test_login_token_expires_after_the_configured_minutes(
    client: TestClient, settings: Settings
) -> None:
    register_ada(client)
    settings.access_token_expire_minutes = 15

    response = client.post(LOGIN_URL, json={"email": "ada@example.com", "password": PASSWORD})

    assert response.status_code == 200
    claims = decode(response.json()["access_token"])
    assert claims["exp"] == int((TEST_NOW + timedelta(minutes=15)).timestamp())


def test_login_rejects_a_wrong_password_with_401(client: TestClient) -> None:
    register_ada(client)

    response = client.post(LOGIN_URL, json={"email": "ada@example.com", "password": "wrong-horse"})

    assert response.status_code == 401
    assert response.json()["error"] == "INVALID_CREDENTIALS"


def test_login_gives_the_same_401_for_unknown_email_and_wrong_password(
    client: TestClient,
) -> None:
    register_ada(client)

    wrong_password = client.post(
        LOGIN_URL, json={"email": "ada@example.com", "password": "wrong-horse"}
    )
    unknown_email = client.post(
        LOGIN_URL, json={"email": "nobody@example.com", "password": PASSWORD}
    )

    assert unknown_email.status_code == 401
    assert unknown_email.json() == wrong_password.json()
