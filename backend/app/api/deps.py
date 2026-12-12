from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session, sessionmaker

from app.auth.service import AuthService
from app.bookings.repository import BookingRepository, SqlAlchemyBookingRepository
from app.bookings.service import BookingService
from app.core.clock import Clock
from app.core.config import Settings
from app.core.security import BcryptPasswordHasher, PasswordHasher
from app.core.tokens import JwtTokenService
from app.events.repository import EventRepository, SqlAlchemyEventRepository
from app.events.service import EventService
from app.users.repository import SqlAlchemyUserRepository, UserRepository


def get_app_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


def get_clock(request: Request) -> Clock:
    clock: Clock = request.app.state.clock
    return clock


def get_session(request: Request) -> Iterator[Session]:
    session_factory: sessionmaker[Session] = request.app.state.session_factory
    with session_factory() as session:
        yield session


def get_user_repository(session: Annotated[Session, Depends(get_session)]) -> UserRepository:
    return SqlAlchemyUserRepository(session)


def get_password_hasher(
    settings: Annotated[Settings, Depends(get_app_settings)],
) -> PasswordHasher:
    return BcryptPasswordHasher(rounds=settings.bcrypt_rounds)


def get_token_service(
    settings: Annotated[Settings, Depends(get_app_settings)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> JwtTokenService:
    return JwtTokenService(
        secret=settings.jwt_secret,
        expire_minutes=settings.access_token_expire_minutes,
        clock=clock,
    )


def get_auth_service(
    users: Annotated[UserRepository, Depends(get_user_repository)],
    hasher: Annotated[PasswordHasher, Depends(get_password_hasher)],
    tokens: Annotated[JwtTokenService, Depends(get_token_service)],
) -> AuthService:
    return AuthService(users=users, hasher=hasher, tokens=tokens)


def get_event_repository(session: Annotated[Session, Depends(get_session)]) -> EventRepository:
    return SqlAlchemyEventRepository(session)


def get_event_service(
    events: Annotated[EventRepository, Depends(get_event_repository)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> EventService:
    return EventService(events=events, clock=clock)


def get_booking_repository(session: Annotated[Session, Depends(get_session)]) -> BookingRepository:
    return SqlAlchemyBookingRepository(session)


def get_booking_service(
    session: Annotated[Session, Depends(get_session)],
    bookings: Annotated[BookingRepository, Depends(get_booking_repository)],
    events: Annotated[EventRepository, Depends(get_event_repository)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> BookingService:
    return BookingService(bookings=bookings, events=events, clock=clock, transaction=session)
