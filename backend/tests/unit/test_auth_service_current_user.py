from datetime import timedelta

import pytest

from app.auth.service import AuthService
from app.core.clock import FixedClock
from app.core.security import BcryptPasswordHasher
from app.domain.errors import InvalidTokenError
from tests.unit.factories import UNIT_EXPIRE_MINUTES, UNIT_NOW, build_token_service
from tests.unit.fakes import InMemoryUserRepository

FAST_ROUNDS = 4
PASSWORD = "correct-horse"


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(UNIT_NOW)


@pytest.fixture
def users() -> InMemoryUserRepository:
    return InMemoryUserRepository()


@pytest.fixture
def service(users: InMemoryUserRepository, clock: FixedClock) -> AuthService:
    service = AuthService(
        users=users,
        hasher=BcryptPasswordHasher(rounds=FAST_ROUNDS),
        tokens=build_token_service(clock),
    )
    service.register(name="Ada Lovelace", email="ada@example.com", password=PASSWORD)
    return service


def login_token(service: AuthService) -> str:
    return service.login(email="ada@example.com", password=PASSWORD).access_token


def test_current_user_returns_the_user_the_token_was_issued_for(service: AuthService) -> None:
    token = login_token(service)

    user = service.current_user(token)

    assert user.email == "ada@example.com"


def test_current_user_rejects_an_expired_token(service: AuthService, clock: FixedClock) -> None:
    token = login_token(service)
    clock.moment = UNIT_NOW + timedelta(minutes=UNIT_EXPIRE_MINUTES)

    with pytest.raises(InvalidTokenError):
        service.current_user(token)


def test_current_user_rejects_a_tampered_token(service: AuthService) -> None:
    token = login_token(service)
    tampered = token[:-2] + ("AA" if not token.endswith("AA") else "BB")

    with pytest.raises(InvalidTokenError):
        service.current_user(tampered)


def test_current_user_rejects_a_token_for_a_user_that_no_longer_exists(
    service: AuthService, users: InMemoryUserRepository
) -> None:
    token = login_token(service)
    users.users.clear()

    with pytest.raises(InvalidTokenError):
        service.current_user(token)
