import pytest

from app.auth.service import AuthService
from app.core.security import BcryptPasswordHasher
from app.domain.errors import InvalidCredentialsError
from tests.unit.factories import build_token_service
from tests.unit.fakes import InMemoryUserRepository

FAST_ROUNDS = 4


class CountingHasher(BcryptPasswordHasher):
    def __init__(self) -> None:
        super().__init__(rounds=FAST_ROUNDS)
        self.verify_calls = 0

    def verify(self, password: str, password_hash: str) -> bool:
        self.verify_calls += 1
        return super().verify(password, password_hash)


def test_login_with_an_unknown_email_still_checks_a_password_hash() -> None:
    hasher = CountingHasher()
    service = AuthService(
        users=InMemoryUserRepository(), hasher=hasher, tokens=build_token_service()
    )

    with pytest.raises(InvalidCredentialsError):
        service.login(email="nobody@example.com", password="correct-horse")

    assert hasher.verify_calls == 1
