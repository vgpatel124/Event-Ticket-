from dataclasses import replace
from datetime import timedelta

import pytest

from app.core.clock import FixedClock
from app.domain.enums import Category
from app.domain.errors import DuplicateEventCodeError, EventNotFoundError
from app.events.service import EventDetails, EventService
from tests.unit.factories import UNIT_NOW
from tests.unit.fakes import InMemoryEventRepository


def build_details(code: str) -> EventDetails:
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
def clock() -> FixedClock:
    return FixedClock(UNIT_NOW)


@pytest.fixture
def service(clock: FixedClock) -> EventService:
    return EventService(events=InMemoryEventRepository(), clock=clock)


def test_update_event_replaces_the_details_and_stamps_updated_at(
    service: EventService, clock: FixedClock
) -> None:
    event = service.create_event(build_details("JAZZ"))
    clock.moment = UNIT_NOW + timedelta(hours=1)
    changes = replace(build_details("JAZZ"), name="Late Jazz", ticket_price_cents=3000)

    updated = service.update_event(event.id, changes)

    assert updated.name == "Late Jazz"
    assert updated.ticket_price_cents == 3000
    assert updated.created_at == UNIT_NOW
    assert updated.updated_at == UNIT_NOW + timedelta(hours=1)


def test_update_event_keeps_its_own_code(service: EventService) -> None:
    event = service.create_event(build_details("JAZZ"))

    updated = service.update_event(event.id, replace(build_details("JAZZ"), venue="Ronnie's"))

    assert updated.code == "JAZZ"
    assert updated.venue == "Ronnie's"


def test_update_event_rejects_a_code_used_by_another_event(service: EventService) -> None:
    service.create_event(build_details("ROCK"))
    event = service.create_event(build_details("JAZZ"))

    with pytest.raises(DuplicateEventCodeError):
        service.update_event(event.id, build_details("ROCK"))

    assert event.code == "JAZZ"


def test_update_event_raises_for_an_unknown_id(service: EventService) -> None:
    with pytest.raises(EventNotFoundError):
        service.update_event(999, build_details("JAZZ"))
