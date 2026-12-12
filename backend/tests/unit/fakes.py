from datetime import datetime

from app.db.models import Booking, Event, User
from app.domain.enums import BookingStatus
from app.events.criteria import EventSearchCriteria


class InMemoryUserRepository:
    def __init__(self) -> None:
        self.users: list[User] = []

    def find_by_id(self, user_id: int) -> User | None:
        return next((user for user in self.users if user.id == user_id), None)

    def find_by_email(self, email: str) -> User | None:
        return next((user for user in self.users if user.email == email), None)

    def add(self, user: User) -> User:
        user.id = len(self.users) + 1
        self.users.append(user)
        return user


def contains_text(value: str, term: str | None) -> bool:
    return not term or term.lower() in value.lower()


def in_date_window(starts_at: datetime, criteria: EventSearchCriteria) -> bool:
    earliest = criteria.starts_from()
    cutoff = criteria.starts_before()
    return (earliest is None or starts_at >= earliest) and (cutoff is None or starts_at < cutoff)


def in_price_range(price_cents: int, criteria: EventSearchCriteria) -> bool:
    lowest = criteria.min_price_cents
    highest = criteria.max_price_cents
    return (lowest is None or price_cents >= lowest) and (highest is None or price_cents <= highest)


def matches(event: Event, criteria: EventSearchCriteria) -> bool:
    return (
        contains_text(event.name, criteria.name)
        and contains_text(event.venue, criteria.venue)
        and (criteria.category is None or event.category == criteria.category)
        and in_date_window(event.starts_at, criteria)
        and in_price_range(event.ticket_price_cents, criteria)
    )


class InMemoryEventRepository:
    def __init__(self) -> None:
        self.events: list[Event] = []
        self.bookings: list[Booking] = []

    def has_confirmed_bookings(self, event_id: int) -> bool:
        return any(
            booking.event_id == event_id and booking.status == BookingStatus.CONFIRMED
            for booking in self.bookings
        )

    def find_by_id(self, event_id: int) -> Event | None:
        return next(
            (event for event in self.events if event.id == event_id and event.deleted_at is None),
            None,
        )

    def find_upcoming(self, now: datetime) -> list[Event]:
        upcoming = [
            event for event in self.events if event.starts_at > now and event.deleted_at is None
        ]
        return sorted(upcoming, key=lambda event: event.starts_at)

    def search(self, criteria: EventSearchCriteria, now: datetime) -> list[Event]:
        return [event for event in self.find_upcoming(now) if matches(event, criteria)]

    def find_by_code(self, code: str) -> Event | None:
        return next((event for event in self.events if event.code == code), None)

    def add(self, event: Event) -> Event:
        event.id = len(self.events) + 1
        self.events.append(event)
        return event

    def save(self, event: Event) -> Event:
        return event

    def take_seats(self, event_id: int, seats: int) -> bool:
        event = self.find_by_id(event_id)
        if event is None or event.seats_available < seats:
            return False
        event.seats_available -= seats
        return True

    def add_seats(self, event_id: int, seats: int) -> bool:
        event = self.find_by_id(event_id)
        if event is None:
            return False
        event.seats_available += seats
        return True


class InMemoryBookingRepository:
    def __init__(self, bookings: list[Booking] | None = None) -> None:
        self.bookings: list[Booking] = [] if bookings is None else bookings

    def find_by_id(self, booking_id: int) -> Booking | None:
        return next((booking for booking in self.bookings if booking.id == booking_id), None)

    def cancel(self, booking_id: int, cancelled_at: datetime) -> bool:
        booking = self.find_by_id(booking_id)
        if booking is None or booking.status != BookingStatus.CONFIRMED:
            return False
        booking.status = BookingStatus.CANCELLED
        booking.cancelled_at = cancelled_at
        return True

    def add(self, booking: Booking) -> Booking:
        booking.id = len(self.bookings) + 1
        self.bookings.append(booking)
        return booking

    def find_by_user(self, user_id: int) -> list[Booking]:
        owned = [booking for booking in self.bookings if booking.user_id == user_id]
        return sorted(owned, key=lambda booking: (booking.booked_at, booking.id), reverse=True)


class FakeTransaction:
    def __init__(self) -> None:
        self.commits = 0
        self.rollbacks = 0

    def commit(self) -> None:
        self.commits += 1

    def rollback(self) -> None:
        self.rollbacks += 1
