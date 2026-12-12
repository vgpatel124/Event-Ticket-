from dataclasses import dataclass

from app.core.security import DUMMY_PASSWORD_HASH, PasswordHasher
from app.core.tokens import JwtTokenService
from app.db.models import User
from app.domain.enums import Role
from app.domain.errors import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidTokenError,
)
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
        user = self.users.find_by_email(normalize_email(email))
        if user is None:
            self.hasher.verify(password, DUMMY_PASSWORD_HASH)
            raise InvalidCredentialsError
        if not self.hasher.verify(password, user.password_hash):
            raise InvalidCredentialsError
        token = self.tokens.issue(user_id=user.id, role=user.role)
        return LoginResult(access_token=token, user=user)

    def current_user(self, token: str) -> User:
        claims = self.tokens.read(token)
        user = self.users.find_by_id(claims.user_id)
        if user is None:
            raise InvalidTokenError
        return user

    def ensure_admin(self, name: str, email: str, password: str) -> User:
        normalized_email = normalize_email(email)
        existing = self.users.find_by_email(normalized_email)
        if existing is None:
            admin = User(
                name=name,
                email=normalized_email,
                password_hash=self.hasher.hash(password),
                role=Role.ADMIN,
            )
            return self.users.add(admin)
        if existing.role != Role.ADMIN:
            raise EmailAlreadyRegisteredError
        return existing
