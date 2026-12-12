from app.bookings.repository import BookingRepository
from app.core.clock import Clock
from app.core.transaction import Transaction
from app.db.models import Booking
from app.domain.enums import BookingStatus
from app.domain.errors import EventNotFoundError
from app.events.repository import EventRepository


class BookingService:
    def __init__(
        self,
        bookings: BookingRepository,
        events: EventRepository,
        clock: Clock,
        transaction: Transaction,
    ) -> None:
        self.bookings = bookings
        self.events = events
        self.clock = clock
        self.transaction = transaction

    def book_tickets(self, user_id: int, event_id: int, tickets: int) -> Booking:
        event = self.events.find_by_id(event_id)
        if event is None:
            raise EventNotFoundError
        self.events.take_seats(event.id, tickets)
        booking = self.bookings.add(
            Booking(
                user_id=user_id,
                event_id=event.id,
                tickets=tickets,
                unit_price_cents=event.ticket_price_cents,
                total_price_cents=event.ticket_price_cents * tickets,
                status=BookingStatus.CONFIRMED,
                booked_at=self.clock.now(),
                cancelled_at=None,
            )
        )
        self.transaction.commit()
        return booking
