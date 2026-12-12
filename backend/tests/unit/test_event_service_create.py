from datetime import timedelta

import pytest

from app.core.clock import FixedClock
from app.domain.enums import Category
from app.domain.errors import DuplicateEventCodeError
from app.events.service import EventDetails, EventService
from tests.unit.factories import UNIT_NOW
from tests.unit.fakes import InMemoryEventRepository


def build_details(code: str = "JAZZ-2026") -> EventDetails:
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


def test_create_event_stores_the_details_and_timestamps(
    service: EventService, events: InMemoryEventRepository
) -> None:
    event = service.create_event(build_details())

    assert events.events == [event]
    assert event.code == "JAZZ-2026"
    assert event.ticket_price_cents == 2500
    assert event.seats_available == 100
    assert event.created_at == UNIT_NOW
    assert event.updated_at == UNIT_NOW
    assert event.deleted_at is None


def test_create_event_rejects_a_code_that_is_already_used(
    service: EventService, events: InMemoryEventRepository
) -> None:
    service.create_event(build_details())

    with pytest.raises(DuplicateEventCodeError):
        service.create_event(build_details())

    assert len(events.events) == 1
