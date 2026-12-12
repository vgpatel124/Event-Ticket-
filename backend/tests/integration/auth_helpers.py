from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.core.security import BcryptPasswordHasher
from app.db.models import User
from app.domain.enums import Role
from tests.conftest import FAST_BCRYPT_ROUNDS

LOGIN_URL = "/api/auth/login"
REGISTER_URL = "/api/auth/register"
PASSWORD = "correct-horse"
ADMIN_EMAIL = "grace@example.com"
USER_EMAIL = "ada@example.com"


def bearer(client: TestClient, email: str) -> dict[str, str]:
    response = client.post(LOGIN_URL, json={"email": email, "password": PASSWORD})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def admin_headers(client: TestClient, app: FastAPI) -> dict[str, str]:
    session_factory: sessionmaker[Session] = app.state.session_factory
    hasher = BcryptPasswordHasher(rounds=FAST_BCRYPT_ROUNDS)
    with session_factory() as session:
        session.add(
            User(
                name="Grace Hopper",
                email=ADMIN_EMAIL,
                password_hash=hasher.hash(PASSWORD),
                role=Role.ADMIN,
            )
        )
        session.commit()
    return bearer(client, ADMIN_EMAIL)


def user_headers(client: TestClient) -> dict[str, str]:
    client.post(
        REGISTER_URL,
        json={"name": "Ada Lovelace", "email": USER_EMAIL, "password": PASSWORD},
    )
    return bearer(client, USER_EMAIL)
