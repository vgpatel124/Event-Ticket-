from datetime import timedelta

import pytest

from app.db.models import Booking
from app.domain.errors import EventAlreadyStartedError, InsufficientSeatsError
from tests.unit.booking_factories import USER_ID, BookingWorld, build_world


class BookingInsertError(Exception):
    pass


class BrokenBookingStore:
    def add(self, booking: Booking) -> Booking:
        raise BookingInsertError


@pytest.fixture
def world() -> BookingWorld:
    return build_world()


@pytest.mark.parametrize("starts_in", [timedelta(0), timedelta(hours=-1)])
def test_rejects_an_event_that_has_already_started(
    world: BookingWorld, starts_in: timedelta
) -> None:
    event = world.add_event(seats=10, starts_in=starts_in)

    with pytest.raises(EventAlreadyStartedError):
        world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=1)

    assert event.seats_available == 10
    assert world.booking_store.bookings == []
    assert world.transaction.commits == 0


def test_rolls_back_when_the_conditional_seat_update_changes_no_row(
    world: BookingWorld, monkeypatch: pytest.MonkeyPatch
) -> None:
    event = world.add_event(seats=2)
    monkeypatch.setattr(world.event_store, "take_seats", lambda event_id, seats: False)

    with pytest.raises(InsufficientSeatsError):
        world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=2)

    assert world.booking_store.bookings == []
    assert world.transaction.commits == 0
    assert world.transaction.rollbacks == 1


def test_rolls_back_when_saving_the_booking_fails(world: BookingWorld) -> None:
    event = world.add_event(seats=5)
    world.service.bookings = BrokenBookingStore()

    with pytest.raises(BookingInsertError):
        world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=2)

    assert world.transaction.commits == 0
    assert world.transaction.rollbacks == 1
