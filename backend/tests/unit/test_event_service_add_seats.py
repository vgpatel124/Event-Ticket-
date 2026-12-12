from datetime import timedelta

import pytest

from app.core.clock import FixedClock
from app.domain.enums import Category
from app.domain.errors import EventNotFoundError, InvalidSeatCountError
from app.events.service import EventDetails, EventService
from tests.unit.factories import UNIT_NOW
from tests.unit.fakes import InMemoryEventRepository


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(UNIT_NOW)


@pytest.fixture
def service(clock: FixedClock) -> EventService:
    return EventService(events=InMemoryEventRepository(), clock=clock)


def create_event(service: EventService, seats: int = 10) -> int:
    event = service.create_event(
        EventDetails(
            code="JAZZ",
            name="Jazz Night",
            venue="Blue Note",
            category=Category.CONCERT,
            starts_at=UNIT_NOW + timedelta(days=5),
            ticket_price_cents=2500,
            seats_available=seats,
        )
    )
    return event.id


def test_add_seats_increases_seats_available_and_stamps_updated_at(
    service: EventService, clock: FixedClock
) -> None:
    event_id = create_event(service, seats=10)
    clock.moment = UNIT_NOW + timedelta(minutes=5)

    event = service.add_seats(event_id, 15)

    assert event.seats_available == 25
    assert event.updated_at == UNIT_NOW + timedelta(minutes=5)


@pytest.mark.parametrize("seats", [0, -3])
def test_add_seats_rejects_fewer_than_one_seat(service: EventService, seats: int) -> None:
    event_id = create_event(service, seats=10)

    with pytest.raises(InvalidSeatCountError):
        service.add_seats(event_id, seats)

    assert service.get_event(event_id).seats_available == 10


def test_add_seats_rejects_an_unknown_event(service: EventService) -> None:
    with pytest.raises(EventNotFoundError):
        service.add_seats(999, 5)


def test_add_seats_rejects_an_archived_event(service: EventService) -> None:
    event_id = create_event(service)
    service.archive_event(event_id)

    with pytest.raises(EventNotFoundError):
        service.add_seats(event_id, 5)
