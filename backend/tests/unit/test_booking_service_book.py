from datetime import timedelta

import pytest

from app.domain.enums import BookingStatus
from tests.unit.booking_factories import PRICE_CENTS, USER_ID, BookingWorld, build_world
from tests.unit.factories import UNIT_NOW


@pytest.fixture
def world() -> BookingWorld:
    return build_world()


def test_booking_records_user_event_tickets_price_status_and_time(world: BookingWorld) -> None:
    event = world.add_event(seats=10)

    booking = world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=3)

    assert world.booking_store.bookings == [booking]
    assert booking.user_id == USER_ID
    assert booking.event_id == event.id
    assert booking.tickets == 3
    assert booking.unit_price_cents == PRICE_CENTS
    assert booking.total_price_cents == 3 * PRICE_CENTS
    assert booking.status == BookingStatus.CONFIRMED
    assert booking.booked_at == UNIT_NOW
    assert booking.cancelled_at is None


def test_booking_takes_the_seats_and_commits_once(world: BookingWorld) -> None:
    event = world.add_event(seats=10)

    world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=3)

    assert event.seats_available == 7
    assert world.transaction.commits == 1
    assert world.transaction.rollbacks == 0


def test_later_price_change_does_not_change_the_booking_total(world: BookingWorld) -> None:
    event = world.add_event(seats=10, starts_in=timedelta(days=5))
    booking = world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=2)

    event.ticket_price_cents = 9999

    assert booking.unit_price_cents == PRICE_CENTS
    assert booking.total_price_cents == 2 * PRICE_CENTS
