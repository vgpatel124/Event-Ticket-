from dataclasses import dataclass
from datetime import UTC, datetime

from app.core.clock import Clock
from app.db.models import Event
from app.domain.enums import Category
from app.domain.errors import (
    DuplicateEventCodeError,
    EventHasBookingsError,
    EventNotFoundError,
    InvalidSeatCountError,
)
from app.events.criteria import EventSearchCriteria
from app.events.repository import EventRepository

MINIMUM_SEATS_TO_ADD = 1


@dataclass(frozen=True)
class EventDetails:
    code: str
    name: str
    venue: str
    category: Category
    starts_at: datetime
    ticket_price_cents: int
    seats_available: int


class EventService:
    def __init__(self, events: EventRepository, clock: Clock) -> None:
        self.events = events
        self.clock = clock

    def create_event(self, details: EventDetails) -> Event:
        if self.events.find_by_code(details.code) is not None:
            raise DuplicateEventCodeError
        now = self.clock.now()
        event = Event(
            code=details.code,
            name=details.name,
            venue=details.venue,
            category=details.category,
            starts_at=details.starts_at.astimezone(UTC),
            ticket_price_cents=details.ticket_price_cents,
            seats_available=details.seats_available,
            created_at=now,
            updated_at=now,
            deleted_at=None,
        )
        return self.events.add(event)

    def list_upcoming(self) -> list[Event]:
        return self.events.find_upcoming(self.clock.now())

    def get_event(self, event_id: int) -> Event:
        event = self.events.find_by_id(event_id)
        if event is None:
            raise EventNotFoundError
        return event

    def update_event(self, event_id: int, details: EventDetails) -> Event:
        event = self.get_event(event_id)
        owner = self.events.find_by_code(details.code)
        if owner is not None and owner.id != event.id:
            raise DuplicateEventCodeError
        event.code = details.code
        event.name = details.name
        event.venue = details.venue
        event.category = details.category
        event.starts_at = details.starts_at.astimezone(UTC)
        event.ticket_price_cents = details.ticket_price_cents
        event.seats_available = details.seats_available
        event.updated_at = self.clock.now()
        return self.events.save(event)

    def archive_event(self, event_id: int) -> None:
        event = self.get_event(event_id)
        if self.events.has_confirmed_bookings(event.id):
            raise EventHasBookingsError
        now = self.clock.now()
        event.deleted_at = now
        event.updated_at = now
        self.events.save(event)

    def search(self, criteria: EventSearchCriteria) -> list[Event]:
        return self.events.search(criteria, self.clock.now())

    def add_seats(self, event_id: int, seats: int) -> Event:
        if seats < MINIMUM_SEATS_TO_ADD:
            raise InvalidSeatCountError
        event = self.get_event(event_id)
        self.events.add_seats(event.id, seats)
        event.updated_at = self.clock.now()
        return self.events.save(event)
