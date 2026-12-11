from collections.abc import Iterator
from typing import Annotated

import pytest
from fastapi import APIRouter, Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.auth.dependencies import require_admin
from app.core.security import BcryptPasswordHasher
from app.db.models import User
from app.domain.enums import Role
from tests.conftest import FAST_BCRYPT_ROUNDS

ADMIN_ONLY_URL = "/api/test/admin-only"
LOGIN_URL = "/api/auth/login"
REGISTER_URL = "/api/auth/register"
PASSWORD = "correct-horse"


def admin_only(user: Annotated[User, Depends(require_admin)]) -> dict[str, int]:
    return {"user_id": user.id}


@pytest.fixture
def guarded_client(app: FastAPI) -> Iterator[TestClient]:
    router = APIRouter()
    router.add_api_route(ADMIN_ONLY_URL, admin_only, methods=["GET"])
    app.include_router(router)
    with TestClient(app) as test_client:
        yield test_client


def create_admin(app: FastAPI) -> None:
    session_factory: sessionmaker[Session] = app.state.session_factory
    hasher = BcryptPasswordHasher(rounds=FAST_BCRYPT_ROUNDS)
    with session_factory() as session:
        session.add(
            User(
                name="Grace Hopper",
                email="grace@example.com",
                password_hash=hasher.hash(PASSWORD),
                role=Role.ADMIN,
            )
        )
        session.commit()


def login(client: TestClient, email: str) -> dict[str, str]:
    response = client.post(LOGIN_URL, json={"email": email, "password": PASSWORD})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_admin_route_rejects_a_normal_user_with_403(guarded_client: TestClient) -> None:
    guarded_client.post(
        REGISTER_URL,
        json={"name": "Ada Lovelace", "email": "ada@example.com", "password": PASSWORD},
    )

    response = guarded_client.get(ADMIN_ONLY_URL, headers=login(guarded_client, "ada@example.com"))

    assert response.status_code == 403
    assert response.json()["error"] == "ADMIN_REQUIRED"


def test_admin_route_allows_an_admin(guarded_client: TestClient, app: FastAPI) -> None:
    create_admin(app)

    response = guarded_client.get(
        ADMIN_ONLY_URL, headers=login(guarded_client, "grace@example.com")
    )

    assert response.status_code == 200


def test_admin_route_rejects_a_request_without_a_token_with_401(
    guarded_client: TestClient,
) -> None:
    response = guarded_client.get(ADMIN_ONLY_URL)

    assert response.status_code == 401
    assert response.json()["error"] == "INVALID_TOKEN"
