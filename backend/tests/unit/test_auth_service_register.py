import pytest

from app.auth.service import AuthService
from app.core.security import BcryptPasswordHasher
from app.domain.enums import Role
from app.domain.errors import EmailAlreadyRegisteredError
from tests.unit.factories import build_token_service
from tests.unit.fakes import InMemoryUserRepository

FAST_ROUNDS = 4
PASSWORD = "correct-horse"


@pytest.fixture
def users() -> InMemoryUserRepository:
    return InMemoryUserRepository()


@pytest.fixture
def hasher() -> BcryptPasswordHasher:
    return BcryptPasswordHasher(rounds=FAST_ROUNDS)


@pytest.fixture
def service(users: InMemoryUserRepository, hasher: BcryptPasswordHasher) -> AuthService:
    return AuthService(users=users, hasher=hasher, tokens=build_token_service())


def test_register_creates_a_user_with_the_user_role(service: AuthService) -> None:
    user = service.register(name="Ada Lovelace", email="ada@example.com", password=PASSWORD)

    assert user.id == 1
    assert user.name == "Ada Lovelace"
    assert user.email == "ada@example.com"
    assert user.role == Role.USER


def test_register_stores_a_bcrypt_hash_instead_of_the_password(
    service: AuthService, users: InMemoryUserRepository, hasher: BcryptPasswordHasher
) -> None:
    service.register(name="Ada Lovelace", email="ada@example.com", password=PASSWORD)

    stored = users.users[0]
    assert stored.password_hash != PASSWORD
    assert hasher.verify(PASSWORD, stored.password_hash)


def test_register_saves_the_email_in_lowercase(service: AuthService) -> None:
    user = service.register(name="Ada Lovelace", email="Ada@Example.COM", password=PASSWORD)

    assert user.email == "ada@example.com"


def test_register_rejects_an_email_that_is_already_registered(service: AuthService) -> None:
    service.register(name="Ada Lovelace", email="ada@example.com", password=PASSWORD)

    with pytest.raises(EmailAlreadyRegisteredError):
        service.register(name="Another Ada", email="ada@example.com", password=PASSWORD)


def test_register_rejects_the_same_email_in_a_different_case(service: AuthService) -> None:
    service.register(name="Ada Lovelace", email="ada@example.com", password=PASSWORD)

    with pytest.raises(EmailAlreadyRegisteredError):
        service.register(name="Another Ada", email="ADA@example.com", password=PASSWORD)
