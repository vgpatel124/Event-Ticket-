from typing import Protocol

from app.db.models import User


class UserRepository(Protocol):
    def find_by_email(self, email: str) -> User | None: ...

    def add(self, user: User) -> User: ...
