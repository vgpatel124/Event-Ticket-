from datetime import timedelta

import pytest

from app.domain.enums import BookingStatus
from app.domain.errors import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    EventAlreadyStartedError,
    EventHasBookingsError,
    NotBookingOwnerError,
)
from tests.unit.booking_factories import OTHER_USER_ID, USER_ID, BookingWorld, build_world
from tests.unit.factories import UNIT_NOW


@pytest.fixture
def world() -> BookingWorld:
    return build_world()


def test_owner_cancels_and_gets_the_seats_back(world: BookingWorld) -> None:
    event = world.add_event(seats=10)
    booking = world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=4)
    world.clock.moment = UNIT_NOW + timedelta(hours=1)

    cancelled = world.service.cancel_booking(user_id=USER_ID, booking_id=booking.id)

    assert cancelled.status == BookingStatus.CANCELLED
    assert cancelled.cancelled_at == UNIT_NOW + timedelta(hours=1)
    assert event.seats_available == 10
    assert world.transaction.commits == 2


def test_another_user_cannot_cancel(world: BookingWorld) -> None:
    event = world.add_event(seats=10)
    booking = world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=4)

    with pytest.raises(NotBookingOwnerError):
        world.service.cancel_booking(user_id=OTHER_USER_ID, booking_id=booking.id)

    assert booking.status == BookingStatus.CONFIRMED
    assert event.seats_available == 6


def test_cannot_cancel_after_the_event_started(world: BookingWorld) -> None:
    event = world.add_event(seats=10, starts_in=timedelta(hours=2))
    booking = world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=4)
    world.clock.moment = UNIT_NOW + timedelta(hours=2)

    with pytest.raises(EventAlreadyStartedError):
        world.service.cancel_booking(user_id=USER_ID, booking_id=booking.id)

    assert booking.status == BookingStatus.CONFIRMED
    assert event.seats_available == 6


def test_cancelling_twice_returns_the_seats_once(world: BookingWorld) -> None:
    event = world.add_event(seats=10)
    booking = world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=4)
    world.service.cancel_booking(user_id=USER_ID, booking_id=booking.id)

    with pytest.raises(BookingAlreadyCancelledError):
        world.service.cancel_booking(user_id=USER_ID, booking_id=booking.id)

    assert event.seats_available == 10


def test_rolls_back_when_the_status_update_changes_no_row(
    world: BookingWorld, monkeypatch: pytest.MonkeyPatch
) -> None:
    event = world.add_event(seats=10)
    booking = world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=4)
    monkeypatch.setattr(world.booking_store, "cancel", lambda booking_id, cancelled_at: False)

    with pytest.raises(BookingAlreadyCancelledError):
        world.service.cancel_booking(user_id=USER_ID, booking_id=booking.id)

    assert event.seats_available == 6
    assert world.transaction.rollbacks == 1


def test_cancelling_an_unknown_booking_raises_not_found(world: BookingWorld) -> None:
    with pytest.raises(BookingNotFoundError):
        world.service.cancel_booking(user_id=USER_ID, booking_id=999)


def test_event_with_confirmed_bookings_cannot_be_archived(world: BookingWorld) -> None:
    event = world.add_event(seats=10)
    world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=1)

    with pytest.raises(EventHasBookingsError):
        world.events.archive_event(event.id)

    assert event.deleted_at is None


def test_event_with_only_cancelled_bookings_can_be_archived(world: BookingWorld) -> None:
    event = world.add_event(seats=10)
    booking = world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=1)
    world.service.cancel_booking(user_id=USER_ID, booking_id=booking.id)

    world.events.archive_event(event.id)

    assert event.deleted_at == UNIT_NOW
