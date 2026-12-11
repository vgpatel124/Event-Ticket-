from datetime import UTC, datetime

from app.core.clock import FixedClock
from app.core.tokens import JwtTokenService

UNIT_SECRET = "unit-test-secret-that-is-long-enough-for-hs256"
UNIT_NOW = datetime(2026, 1, 15, 12, 0, tzinfo=UTC)
UNIT_EXPIRE_MINUTES = 60


def build_token_service(clock: FixedClock | None = None) -> JwtTokenService:
    return JwtTokenService(
        secret=UNIT_SECRET,
        expire_minutes=UNIT_EXPIRE_MINUTES,
        clock=clock or FixedClock(UNIT_NOW),
    )
