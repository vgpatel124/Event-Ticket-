from datetime import timedelta

from fastapi import FastAPI
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.bookings.repository import BookingRepository, SqlAlchemyBookingRepository
from app.bookings.service import BookingService
from app.core.clock import FixedClock
from app.db.models import Booking, Event, User
from app.domain.enums import Category, Role
from app.events.repository import SqlAlchemyEventRepository
from tests.conftest import TEST_NOW


def session_factory(app: FastAPI) -> sessionmaker[Session]:
    factory: sessionmaker[Session] = app.state.session_factory
    return factory


def seed_user_and_event(app: FastAPI, seats: int) -> tuple[int, int]:
    with session_factory(app)() as session:
        user = User(name="Ada", email="ada@example.com", password_hash="x", role=Role.USER)
        event = Event(
            code="JAZZ",
            name="Jazz Night",
            venue="Blue Note",
            category=Category.CONCERT,
            starts_at=TEST_NOW + timedelta(days=5),
            ticket_price_cents=2500,
            seats_available=seats,
            created_at=TEST_NOW,
            updated_at=TEST_NOW,
        )
        session.add_all([user, event])
        session.commit()
        return user.id, event.id


def build_service(session: Session, bookings: BookingRepository | None = None) -> BookingService:
    return BookingService(
        bookings=bookings or SqlAlchemyBookingRepository(session),
        events=SqlAlchemyEventRepository(session),
        clock=FixedClock(TEST_NOW),
        transaction=session,
    )


def seats_and_bookings(app: FastAPI, event_id: int) -> tuple[int, int]:
    with session_factory(app)() as session:
        seats = session.scalars(select(Event.seats_available).where(Event.id == event_id)).one()
        count = session.scalar(select(func.count()).select_from(Booking)) or 0
        return seats, count
