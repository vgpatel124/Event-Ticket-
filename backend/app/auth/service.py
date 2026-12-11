from dataclasses import dataclass

from app.core.security import PasswordHasher
from app.core.tokens import JwtTokenService
from app.db.models import User
from app.domain.enums import Role
from app.domain.errors import EmailAlreadyRegisteredError
from app.users.repository import UserRepository


@dataclass(frozen=True)
class LoginResult:
    access_token: str
    user: User


def normalize_email(email: str) -> str:
    return email.strip().lower()


class AuthService:
    def __init__(
        self, users: UserRepository, hasher: PasswordHasher, tokens: JwtTokenService
    ) -> None:
        self.users = users
        self.hasher = hasher
        self.tokens = tokens

    def register(self, name: str, email: str, password: str) -> User:
        normalized_email = normalize_email(email)
        if self.users.find_by_email(normalized_email) is not None:
            raise EmailAlreadyRegisteredError
        user = User(
            name=name,
            email=normalized_email,
            password_hash=self.hasher.hash(password),
            role=Role.USER,
        )
        return self.users.add(user)

    def login(self, email: str, password: str) -> LoginResult:
        raise NotImplementedError
