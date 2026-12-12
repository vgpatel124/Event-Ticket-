from app.bookings.repository import BookingRepository
from app.core.clock import Clock
from app.core.transaction import Transaction
from app.db.models import Booking, Event
from app.domain.enums import BookingStatus
from app.domain.errors import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    EventAlreadyStartedError,
    EventNotFoundError,
    InsufficientSeatsError,
    InvalidTicketCountError,
    NotBookingOwnerError,
)
from app.events.repository import EventRepository

MINIMUM_TICKETS = 1
SOLD_OUT_MESSAGE = "This event is sold out."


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
        if tickets < MINIMUM_TICKETS:
            raise InvalidTicketCountError
        event = self.find_bookable_event(event_id, tickets)
        try:
            booking = self.reserve(user_id, event, tickets)
        except Exception:
            self.transaction.rollback()
            raise
        self.transaction.commit()
        return booking

    def reserve(self, user_id: int, event: Event, tickets: int) -> Booking:
        if not self.events.take_seats(event.id, tickets):
            raise InsufficientSeatsError
        return self.bookings.add(
            Booking(
                user_id=user_id,
                event_id=event.id,
                event=event,
                tickets=tickets,
                unit_price_cents=event.ticket_price_cents,
                total_price_cents=event.ticket_price_cents * tickets,
                status=BookingStatus.CONFIRMED,
                booked_at=self.clock.now(),
                cancelled_at=None,
            )
        )

    def find_bookable_event(self, event_id: int, tickets: int) -> Event:
        event = self.events.find_by_id(event_id)
        if event is None:
            raise EventNotFoundError
        if event.starts_at <= self.clock.now():
            raise EventAlreadyStartedError
        if event.seats_available == 0:
            raise InsufficientSeatsError(SOLD_OUT_MESSAGE)
        if tickets > event.seats_available:
            raise InsufficientSeatsError
        return event

    def list_bookings(self, user_id: int) -> list[Booking]:
        return self.bookings.find_by_user(user_id)

    def cancel_booking(self, user_id: int, booking_id: int) -> Booking:
        booking = self.find_cancellable_booking(user_id, booking_id)
        try:
            self.release(booking)
        except Exception:
            self.transaction.rollback()
            raise
        self.transaction.commit()
        return booking

    def find_cancellable_booking(self, user_id: int, booking_id: int) -> Booking:
        booking = self.bookings.find_by_id(booking_id)
        if booking is None:
            raise BookingNotFoundError
        if booking.user_id != user_id:
            raise NotBookingOwnerError
        if booking.event.starts_at <= self.clock.now():
            raise EventAlreadyStartedError
        if booking.status == BookingStatus.CANCELLED:
            raise BookingAlreadyCancelledError
        return booking

    def release(self, booking: Booking) -> None:
        if not self.bookings.cancel(booking.id, self.clock.now()):
            raise BookingAlreadyCancelledError
        self.events.add_seats(booking.event_id, booking.tickets)
