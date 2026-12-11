from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from jwt.types import Options

from app.core.clock import Clock
from app.domain.enums import Role
from app.domain.errors import InvalidTokenError

ALGORITHM = "HS256"
REQUIRED_CLAIMS = ["sub", "role", "exp"]
DECODE_OPTIONS: Options = {
    "verify_exp": False,
    "verify_iat": False,
    "require": REQUIRED_CLAIMS,
}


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
        issued_at = self.clock.now()
        expires_at = issued_at + timedelta(minutes=self.expire_minutes)
        payload = {
            "sub": str(user_id),
            "role": role.value,
            "iat": int(issued_at.timestamp()),
            "exp": int(expires_at.timestamp()),
        }
        return jwt.encode(payload, self.secret, algorithm=ALGORITHM)

    def read(self, token: str) -> TokenClaims:
        payload = self.decode(token)
        expires_at = datetime.fromtimestamp(payload["exp"], UTC)
        if self.clock.now() >= expires_at:
            raise InvalidTokenError
        return TokenClaims(
            user_id=int(payload["sub"]),
            role=Role(payload["role"]),
            expires_at=expires_at,
        )

    def decode(self, token: str) -> dict[str, Any]:
        try:
            return jwt.decode(token, self.secret, algorithms=[ALGORITHM], options=DECODE_OPTIONS)
        except jwt.PyJWTError as error:
            raise InvalidTokenError from error
