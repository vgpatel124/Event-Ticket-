from typing import Protocol

import bcrypt

ENCODING = "utf-8"


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...

    def verify(self, password: str, password_hash: str) -> bool: ...


class BcryptPasswordHasher:
    def __init__(self, rounds: int) -> None:
        self.rounds = rounds

    def hash(self, password: str) -> str:
        salt = bcrypt.gensalt(rounds=self.rounds)
        return bcrypt.hashpw(password.encode(ENCODING), salt).decode(ENCODING)

    def verify(self, password: str, password_hash: str) -> bool:
        return bcrypt.checkpw(password.encode(ENCODING), password_hash.encode(ENCODING))
