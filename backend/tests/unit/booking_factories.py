from dataclasses import dataclass
from datetime import timedelta

from app.bookings.service import BookingService
from app.core.clock import FixedClock
from app.db.models import Event
from app.domain.enums import Category
from app.events.service import EventDetails, EventService
from tests.unit.factories import UNIT_NOW
from tests.unit.fakes import FakeTransaction, InMemoryBookingRepository, InMemoryEventRepository

USER_ID = 7
OTHER_USER_ID = 8
PRICE_CENTS = 2500


@dataclass
class BookingWorld:
    service: BookingService
    events: EventService
    event_store: InMemoryEventRepository
    booking_store: InMemoryBookingRepository
    transaction: FakeTransaction
    clock: FixedClock

    def add_event(
        self, seats: int = 10, starts_in: timedelta = timedelta(days=5), code: str = "JAZZ"
    ) -> Event:
        return self.events.create_event(
            EventDetails(
                code=code,
                name="Jazz Night",
                venue="Blue Note",
                category=Category.CONCERT,
                starts_at=UNIT_NOW + starts_in,
                ticket_price_cents=PRICE_CENTS,
                seats_available=seats,
            )
        )


def build_world() -> BookingWorld:
    clock = FixedClock(UNIT_NOW)
    event_store = InMemoryEventRepository()
    booking_store = InMemoryBookingRepository(event_store.bookings)
    transaction = FakeTransaction()
    service = BookingService(
        bookings=booking_store, events=event_store, clock=clock, transaction=transaction
    )
    return BookingWorld(
        service=service,
        events=EventService(events=event_store, clock=clock),
        event_store=event_store,
        booking_store=booking_store,
        transaction=transaction,
        clock=clock,
    )
