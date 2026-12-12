from datetime import timedelta

from tests.unit.booking_factories import OTHER_USER_ID, USER_ID, build_world
from tests.unit.factories import UNIT_NOW


def test_list_bookings_returns_only_the_user_bookings_newest_first() -> None:
    world = build_world()
    event = world.add_event(seats=20)
    first = world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=1)
    world.clock.moment = UNIT_NOW + timedelta(minutes=1)
    world.service.book_tickets(user_id=OTHER_USER_ID, event_id=event.id, tickets=1)
    world.clock.moment = UNIT_NOW + timedelta(minutes=2)
    latest = world.service.book_tickets(user_id=USER_ID, event_id=event.id, tickets=2)

    bookings = world.service.list_bookings(USER_ID)

    assert bookings == [latest, first]


def test_list_bookings_is_empty_for_a_user_without_bookings() -> None:
    assert build_world().service.list_bookings(USER_ID) == []
