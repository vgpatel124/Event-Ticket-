from typing import Protocol

import bcrypt

ENCODING = "utf-8"
MAXIMUM_PASSWORD_BYTES = 72
DUMMY_PASSWORD_HASH = "$2b$12$gzUWf0.skc3e9hdayQYYte3XP/bZKHNbHLzQOAQxks3Sbqqx0cNRK"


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
        if len(password.encode(ENCODING)) > MAXIMUM_PASSWORD_BYTES:
            return False
        return bcrypt.checkpw(password.encode(ENCODING), password_hash.encode(ENCODING))
