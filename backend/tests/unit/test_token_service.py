from datetime import timedelta

import jwt
import pytest

from app.core.clock import FixedClock
from app.core.tokens import JwtTokenService, TokenClaims
from app.domain.enums import Role
from app.domain.errors import InvalidTokenError
from tests.unit.factories import (
    UNIT_EXPIRE_MINUTES,
    UNIT_NOW,
    UNIT_SECRET,
    build_token_service,
)


def decode_without_checks(token: str) -> dict[str, object]:
    return jwt.decode(token, UNIT_SECRET, algorithms=["HS256"], options={"verify_exp": False})


def test_issued_token_carries_user_id_role_and_expiry() -> None:
    token = build_token_service().issue(user_id=7, role=Role.ADMIN)

    claims = decode_without_checks(token)
    expected_expiry = UNIT_NOW + timedelta(minutes=UNIT_EXPIRE_MINUTES)
    assert claims["sub"] == "7"
    assert claims["role"] == "admin"
    assert claims["exp"] == int(expected_expiry.timestamp())


def test_expiry_follows_the_configured_minutes() -> None:
    service = JwtTokenService(secret=UNIT_SECRET, expire_minutes=15, clock=FixedClock(UNIT_NOW))

    claims = decode_without_checks(service.issue(user_id=1, role=Role.USER))

    assert claims["exp"] == int((UNIT_NOW + timedelta(minutes=15)).timestamp())


def test_read_returns_the_claims_of_a_valid_token() -> None:
    service = build_token_service()

    claims = service.read(service.issue(user_id=7, role=Role.USER))

    assert claims == TokenClaims(
        user_id=7,
        role=Role.USER,
        expires_at=UNIT_NOW + timedelta(minutes=UNIT_EXPIRE_MINUTES),
    )


def test_read_rejects_an_expired_token() -> None:
    clock = FixedClock(UNIT_NOW)
    service = build_token_service(clock)
    token = service.issue(user_id=7, role=Role.USER)

    clock.moment = UNIT_NOW + timedelta(minutes=UNIT_EXPIRE_MINUTES, seconds=1)

    with pytest.raises(InvalidTokenError):
        service.read(token)


def test_read_rejects_a_token_signed_with_another_secret() -> None:
    other = JwtTokenService(
        secret="another-secret-that-is-long-enough-for-hs256",
        expire_minutes=UNIT_EXPIRE_MINUTES,
        clock=FixedClock(UNIT_NOW),
    )
    token = other.issue(user_id=7, role=Role.USER)

    with pytest.raises(InvalidTokenError):
        build_token_service().read(token)


def test_read_rejects_a_tampered_token() -> None:
    service = build_token_service()
    header, payload, signature = service.issue(user_id=7, role=Role.USER).split(".")
    tampered = ".".join([header, payload, signature[:-2] + "xx"])

    with pytest.raises(InvalidTokenError):
        service.read(tampered)


def test_read_rejects_text_that_is_not_a_token() -> None:
    with pytest.raises(InvalidTokenError):
        build_token_service().read("not-a-token")
