from datetime import datetime
from typing import Protocol

from sqlalchemy import CursorResult, Select, exists, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import Booking, Event
from app.domain.enums import BookingStatus
from app.domain.errors import DuplicateEventCodeError
from app.events.criteria import EventSearchCriteria

EventQuery = Select[Event]
DUPLICATE_CODE_MARKERS = ("events.code", "Key (code)=")


def filter_ranges(query: EventQuery, criteria: EventSearchCriteria) -> EventQuery:
    starts_from = criteria.starts_from()
    starts_before = criteria.starts_before()
    if starts_from is not None:
        query = query.where(Event.starts_at >= starts_from)
    if starts_before is not None:
        query = query.where(Event.starts_at < starts_before)
    if criteria.min_price_cents is not None:
        query = query.where(Event.ticket_price_cents >= criteria.min_price_cents)
    if criteria.max_price_cents is not None:
        query = query.where(Event.ticket_price_cents <= criteria.max_price_cents)
    return query


class EventRepository(Protocol):
    def find_by_id(self, event_id: int) -> Event | None: ...

    def find_upcoming(self, now: datetime) -> list[Event]: ...

    def search(self, criteria: EventSearchCriteria, now: datetime) -> list[Event]: ...

    def find_by_code(self, code: str) -> Event | None: ...

    def add(self, event: Event) -> Event: ...

    def save(self, event: Event) -> Event: ...

    def take_seats(self, event_id: int, seats: int) -> bool: ...

    def add_seats(self, event_id: int, seats: int) -> bool: ...

    def has_confirmed_bookings(self, event_id: int) -> bool: ...


def is_duplicate_code(error: IntegrityError) -> bool:
    message = str(error.orig)
    return any(marker in message for marker in DUPLICATE_CODE_MARKERS)


class SqlAlchemyEventRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_id(self, event_id: int) -> Event | None:
        query = select(Event).where(Event.id == event_id, Event.deleted_at.is_(None))
        return self.session.scalars(query).one_or_none()

    def find_upcoming(self, now: datetime) -> list[Event]:
        query = (
            select(Event)
            .where(Event.starts_at > now, Event.deleted_at.is_(None))
            .order_by(Event.starts_at, Event.id)
        )
        return list(self.session.scalars(query))

    def find_by_code(self, code: str) -> Event | None:
        return self.session.scalars(select(Event).where(Event.code == code)).one_or_none()

    def add(self, event: Event) -> Event:
        self.session.add(event)
        self.commit()
        return event

    def save(self, event: Event) -> Event:
        self.commit()
        return event

    def commit(self) -> None:
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            if is_duplicate_code(error):
                raise DuplicateEventCodeError from error
            raise

    def search(self, criteria: EventSearchCriteria, now: datetime) -> list[Event]:
        query = (
            select(Event)
            .where(Event.starts_at > now, Event.deleted_at.is_(None))
            .order_by(Event.starts_at, Event.id)
        )
        if criteria.name:
            query = query.where(Event.name.icontains(criteria.name, autoescape=True))
        if criteria.venue:
            query = query.where(Event.venue.icontains(criteria.venue, autoescape=True))
        if criteria.category is not None:
            query = query.where(Event.category == criteria.category)
        return list(self.session.scalars(filter_ranges(query, criteria)))

    def take_seats(self, event_id: int, seats: int) -> bool:
        statement = (
            update(Event)
            .where(
                Event.id == event_id,
                Event.deleted_at.is_(None),
                Event.seats_available >= seats,
            )
            .values(seats_available=Event.seats_available - seats)
            .execution_options(synchronize_session="fetch")
        )
        result = self.session.execute(statement)
        return isinstance(result, CursorResult) and result.rowcount == 1

    def add_seats(self, event_id: int, seats: int) -> bool:
        statement = (
            update(Event)
            .where(Event.id == event_id, Event.deleted_at.is_(None))
            .values(seats_available=Event.seats_available + seats)
            .execution_options(synchronize_session="fetch")
        )
        result = self.session.execute(statement)
        return isinstance(result, CursorResult) and result.rowcount == 1

    def has_confirmed_bookings(self, event_id: int) -> bool:
        query = select(
            exists().where(Booking.event_id == event_id, Booking.status == BookingStatus.CONFIRMED)
        )
        return bool(self.session.scalar(query))
