import pytest

from app.auth.service import AuthService
from app.core.security import BcryptPasswordHasher
from app.domain.enums import Role
from app.domain.errors import InvalidCredentialsError
from tests.unit.factories import build_token_service
from tests.unit.fakes import InMemoryUserRepository

FAST_ROUNDS = 4
PASSWORD = "correct-horse"


@pytest.fixture
def service() -> AuthService:
    service = AuthService(
        users=InMemoryUserRepository(),
        hasher=BcryptPasswordHasher(rounds=FAST_ROUNDS),
        tokens=build_token_service(),
    )
    service.register(name="Ada Lovelace", email="ada@example.com", password=PASSWORD)
    return service


def test_login_returns_a_token_for_the_user_and_the_user(service: AuthService) -> None:
    result = service.login(email="ada@example.com", password=PASSWORD)

    claims = service.tokens.read(result.access_token)
    assert claims.user_id == result.user.id
    assert claims.role == Role.USER
    assert result.user.email == "ada@example.com"


def test_login_matches_the_email_ignoring_case(service: AuthService) -> None:
    result = service.login(email="ADA@Example.com", password=PASSWORD)

    assert result.user.email == "ada@example.com"


def test_login_rejects_a_wrong_password(service: AuthService) -> None:
    with pytest.raises(InvalidCredentialsError):
        service.login(email="ada@example.com", password="wrong-horse")


def test_login_rejects_an_unknown_email_with_the_same_message(service: AuthService) -> None:
    with pytest.raises(InvalidCredentialsError) as unknown_email:
        service.login(email="nobody@example.com", password=PASSWORD)
    with pytest.raises(InvalidCredentialsError) as wrong_password:
        service.login(email="ada@example.com", password="wrong-horse")

    assert unknown_email.value.message == wrong_password.value.message
