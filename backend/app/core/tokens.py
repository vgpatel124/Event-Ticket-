from dataclasses import dataclass
from datetime import datetime

from app.core.clock import Clock
from app.domain.enums import Role


@dataclass(frozen=True)
class TokenClaims:
    user_id: int
    role: Role
    expires_at: datetime


class JwtTokenService:
    def __init__(self, secret: str, expire_minutes: int, clock: Clock) -> None:
        self.secret = secret
        self.expire_minutes = expire_minutes
        self.clock = clock

    def issue(self, user_id: int, role: Role) -> str:
        raise NotImplementedError

    def read(self, token: str) -> TokenClaims:
        raise NotImplementedError
