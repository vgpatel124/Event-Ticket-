from datetime import timedelta

import pytest

from app.core.clock import FixedClock
from app.domain.enums import Category
from app.domain.errors import DuplicateEventCodeError, EventNotFoundError
from app.events.service import EventDetails, EventService
from tests.unit.factories import UNIT_NOW
from tests.unit.fakes import InMemoryEventRepository


def build_details(code: str = "JAZZ") -> EventDetails:
    return EventDetails(
        code=code,
        name="Jazz Night",
        venue="Blue Note",
        category=Category.CONCERT,
        starts_at=UNIT_NOW + timedelta(days=10),
        ticket_price_cents=2500,
        seats_available=100,
    )


@pytest.fixture
def events() -> InMemoryEventRepository:
    return InMemoryEventRepository()


@pytest.fixture
def service(events: InMemoryEventRepository) -> EventService:
    return EventService(events=events, clock=FixedClock(UNIT_NOW))


def test_archive_event_sets_deleted_at_and_keeps_the_row(
    service: EventService, events: InMemoryEventRepository
) -> None:
    event = service.create_event(build_details())

    service.archive_event(event.id)

    assert events.events == [event]
    assert event.deleted_at == UNIT_NOW


def test_archived_event_is_hidden_from_list_get_and_update(service: EventService) -> None:
    event = service.create_event(build_details())

    service.archive_event(event.id)

    assert service.list_upcoming() == []
    with pytest.raises(EventNotFoundError):
        service.get_event(event.id)
    with pytest.raises(EventNotFoundError):
        service.update_event(event.id, build_details())


def test_archiving_twice_raises_not_found(service: EventService) -> None:
    event = service.create_event(build_details())
    service.archive_event(event.id)

    with pytest.raises(EventNotFoundError):
        service.archive_event(event.id)


def test_archive_unknown_event_raises_not_found(service: EventService) -> None:
    with pytest.raises(EventNotFoundError):
        service.archive_event(999)


def test_archived_event_code_stays_reserved(service: EventService) -> None:
    event = service.create_event(build_details())
    service.archive_event(event.id)

    with pytest.raises(DuplicateEventCodeError):
        service.create_event(build_details())
