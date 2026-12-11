from app.core.security import PasswordHasher
from app.db.models import User
from app.users.repository import UserRepository


class AuthService:
    def __init__(self, users: UserRepository, hasher: PasswordHasher) -> None:
        self.users = users
        self.hasher = hasher

    def register(self, name: str, email: str, password: str) -> User:
        raise NotImplementedError
