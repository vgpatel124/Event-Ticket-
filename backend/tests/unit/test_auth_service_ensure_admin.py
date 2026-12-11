import pytest

from app.auth.service import AuthService
from app.core.security import BcryptPasswordHasher
from app.domain.enums import Role
from app.domain.errors import EmailAlreadyRegisteredError
from tests.unit.factories import build_token_service
from tests.unit.fakes import InMemoryUserRepository

FAST_ROUNDS = 4
ADMIN_PASSWORD = "admin-password"


@pytest.fixture
def users() -> InMemoryUserRepository:
    return InMemoryUserRepository()


@pytest.fixture
def service(users: InMemoryUserRepository) -> AuthService:
    return AuthService(
        users=users,
        hasher=BcryptPasswordHasher(rounds=FAST_ROUNDS),
        tokens=build_token_service(),
    )


def test_ensure_admin_creates_an_admin_with_a_hashed_password(service: AuthService) -> None:
    admin = service.ensure_admin(name="Grace", email="grace@example.com", password=ADMIN_PASSWORD)

    assert admin.role == Role.ADMIN
    assert admin.password_hash != ADMIN_PASSWORD
    assert service.hasher.verify(ADMIN_PASSWORD, admin.password_hash)


def test_ensure_admin_stores_the_email_in_lowercase(service: AuthService) -> None:
    admin = service.ensure_admin(name="Grace", email=" Grace@Example.com ", password=ADMIN_PASSWORD)

    assert admin.email == "grace@example.com"


def test_ensure_admin_twice_keeps_a_single_admin(
    service: AuthService, users: InMemoryUserRepository
) -> None:
    first = service.ensure_admin(name="Grace", email="grace@example.com", password=ADMIN_PASSWORD)
    second = service.ensure_admin(name="Grace", email="grace@example.com", password="other-pass")

    assert len(users.users) == 1
    assert second.id == first.id
    assert service.hasher.verify(ADMIN_PASSWORD, second.password_hash)


def test_ensure_admin_refuses_to_promote_an_existing_normal_user(
    service: AuthService, users: InMemoryUserRepository
) -> None:
    service.register(name="Ada", email="ada@example.com", password="correct-horse")

    with pytest.raises(EmailAlreadyRegisteredError):
        service.ensure_admin(name="Ada", email="ada@example.com", password=ADMIN_PASSWORD)

    assert users.users[0].role == Role.USER
