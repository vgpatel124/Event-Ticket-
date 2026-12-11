from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db.models import User

REGISTER_URL = "/api/auth/register"
PASSWORD = "correct-horse"


def registration(**overrides: Any) -> dict[str, Any]:
    return {"name": "Ada Lovelace", "email": "ada@example.com", "password": PASSWORD, **overrides}


def test_register_returns_201_with_the_new_user_and_no_password(client: TestClient) -> None:
    response = client.post(REGISTER_URL, json=registration())

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body == {
        "id": body["id"],
        "name": "Ada Lovelace",
        "email": "ada@example.com",
        "role": "user",
    }


def test_register_rejects_a_duplicate_email_with_409(client: TestClient) -> None:
    client.post(REGISTER_URL, json=registration())

    response = client.post(REGISTER_URL, json=registration(name="Another Ada"))

    assert response.status_code == 409
    assert response.json()["error"] == "EMAIL_ALREADY_REGISTERED"
    assert response.json()["message"]


def test_register_rejects_an_invalid_email_with_422(client: TestClient) -> None:
    response = client.post(REGISTER_URL, json=registration(email="not-an-email"))

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"
    assert "email" in response.json()["message"]


def test_register_rejects_a_password_shorter_than_eight_characters(client: TestClient) -> None:
    response = client.post(REGISTER_URL, json=registration(password="short"))

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"
    assert "password" in response.json()["message"]


def test_register_rejects_a_password_longer_than_72_bytes(client: TestClient) -> None:
    response = client.post(REGISTER_URL, json=registration(password="a" * 73))

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"


def test_register_rejects_a_blank_name(client: TestClient) -> None:
    response = client.post(REGISTER_URL, json=registration(name="   "))

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"


def test_register_ignores_a_role_sent_in_the_body(client: TestClient) -> None:
    response = client.post(REGISTER_URL, json=registration(role="admin"))

    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_register_stores_the_password_as_a_bcrypt_hash(client: TestClient, app: FastAPI) -> None:
    client.post(REGISTER_URL, json=registration())

    with app.state.session_factory() as session:
        user = session.scalars(select(User).where(User.email == "ada@example.com")).one()

    assert user.password_hash != PASSWORD
    assert user.password_hash.startswith("$2b$")
