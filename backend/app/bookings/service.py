from app.bookings.repository import BookingRepository
from app.core.clock import Clock
from app.core.transaction import Transaction
from app.db.models import Booking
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
        raise NotImplementedError
