import pytest

from app.domain.errors import EventNotFoundError, InsufficientSeatsError, InvalidTicketCountError
from tests.unit.booking_factories import USER_ID, BookingWorld, build_world


@pytest.fixture
def world() -> BookingWorld:
    return build_world()


def assert_nothing_booked(world: BookingWorld) -> None:
    assert world.booking_store.bookings == []
    assert world.transaction.commits == 0


@pytest.mark.parametrize("tickets", [0, -1])
def test_rejects_fewer_than_one_ticket(world: BookingWorld, tickets: int) -> None:
    event = world.add_event(seats=10)

    with pytest.raises(InvalidTicketCountError):
        world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=tickets)

    assert event.seats_available == 10
    assert_nothing_booked(world)


def test_rejects_more_tickets_than_seats_available(world: BookingWorld) -> None:
    event = world.add_event(seats=3)

    with pytest.raises(InsufficientSeatsError):
        world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=4)

    assert event.seats_available == 3
    assert_nothing_booked(world)


def test_books_exactly_the_last_seats(world: BookingWorld) -> None:
    event = world.add_event(seats=3)

    world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=3)

    assert event.seats_available == 0


def test_rejects_a_sold_out_event_with_a_sold_out_message(world: BookingWorld) -> None:
    event = world.add_event(seats=0)

    with pytest.raises(InsufficientSeatsError, match="sold out"):
        world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=1)

    assert_nothing_booked(world)


def test_rejects_an_unknown_event(world: BookingWorld) -> None:
    with pytest.raises(EventNotFoundError):
        world.service.book_tickets(user_id=USER_ID, event_id=999, tickets=1)

    assert_nothing_booked(world)


def test_rejects_an_archived_event(world: BookingWorld) -> None:
    event = world.add_event(seats=10)
    world.events.archive_event(event.id)

    with pytest.raises(EventNotFoundError):
        world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=1)

    assert event.seats_available == 10
    assert_nothing_booked(world)
