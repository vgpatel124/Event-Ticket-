from datetime import timedelta

import pytest

from app.core.clock import FixedClock
from app.domain.enums import Category
from app.domain.errors import EventNotFoundError
from app.events.service import EventDetails, EventService
from tests.unit.factories import UNIT_NOW
from tests.unit.fakes import InMemoryEventRepository


def build_details(code: str, starts_in: timedelta) -> EventDetails:
    return EventDetails(
        code=code,
        name=f"Event {code}",
        venue="Blue Note",
        category=Category.CONCERT,
        starts_at=UNIT_NOW + starts_in,
        ticket_price_cents=2500,
        seats_available=100,
    )


@pytest.fixture
def service() -> EventService:
    return EventService(events=InMemoryEventRepository(), clock=FixedClock(UNIT_NOW))


def test_list_upcoming_returns_only_future_events_soonest_first(service: EventService) -> None:
    service.create_event(build_details("LATER", timedelta(days=9)))
    service.create_event(build_details("PAST", timedelta(days=-1)))
    service.create_event(build_details("SOON", timedelta(hours=1)))

    codes = [event.code for event in service.list_upcoming()]

    assert codes == ["SOON", "LATER"]


def test_list_upcoming_excludes_an_event_starting_right_now(service: EventService) -> None:
    service.create_event(build_details("NOW", timedelta(0)))

    assert service.list_upcoming() == []


def test_get_event_returns_the_event(service: EventService) -> None:
    created = service.create_event(build_details("JAZZ", timedelta(days=3)))

    assert service.get_event(created.id) is created


def test_get_event_raises_for_an_unknown_id(service: EventService) -> None:
    with pytest.raises(EventNotFoundError):
        service.get_event(999)
