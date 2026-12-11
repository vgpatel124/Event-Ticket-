import pytest
from fastapi.security import HTTPAuthorizationCredentials

from app.auth.dependencies import get_current_user, require_admin
from app.auth.service import AuthService
from app.core.security import BcryptPasswordHasher
from app.db.models import User
from app.domain.enums import Role
from app.domain.errors import AdminRequiredError, InvalidTokenError
from tests.unit.factories import build_token_service
from tests.unit.fakes import InMemoryUserRepository

FAST_ROUNDS = 4
PASSWORD_HASH = "not-a-real-hash"


def build_user(role: Role) -> User:
    return User(
        id=1, name="Ada Lovelace", email="ada@example.com", password_hash=PASSWORD_HASH, role=role
    )


@pytest.fixture
def service() -> AuthService:
    return AuthService(
        users=InMemoryUserRepository(),
        hasher=BcryptPasswordHasher(rounds=FAST_ROUNDS),
        tokens=build_token_service(),
    )


def test_get_current_user_rejects_a_request_without_credentials(service: AuthService) -> None:
    with pytest.raises(InvalidTokenError):
        get_current_user(credentials=None, service=service)


def test_get_current_user_rejects_credentials_that_are_not_a_valid_token(
    service: AuthService,
) -> None:
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="not-a-token")

    with pytest.raises(InvalidTokenError):
        get_current_user(credentials=credentials, service=service)


def test_require_admin_returns_an_admin_user() -> None:
    admin = build_user(Role.ADMIN)

    assert require_admin(admin) is admin


def test_require_admin_rejects_a_normal_user() -> None:
    with pytest.raises(AdminRequiredError):
        require_admin(build_user(Role.USER))
