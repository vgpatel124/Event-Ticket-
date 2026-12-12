from datetime import timedelta

import pytest

from app.core.clock import FixedClock
from app.domain.enums import Category
from app.events.criteria import EventSearchCriteria
from app.events.service import EventDetails, EventService
from tests.unit.factories import UNIT_NOW
from tests.unit.fakes import InMemoryEventRepository


def add_event(service: EventService, code: str, name: str, venue: str, category: Category) -> None:
    service.create_event(
        EventDetails(
            code=code,
            name=name,
            venue=venue,
            category=category,
            starts_at=UNIT_NOW + timedelta(days=5),
            ticket_price_cents=2500,
            seats_available=100,
        )
    )


@pytest.fixture
def service() -> EventService:
    service = EventService(events=InMemoryEventRepository(), clock=FixedClock(UNIT_NOW))
    add_event(service, "JAZZ", "Late Night Jazz", "Blue Note", Category.CONCERT)
    add_event(service, "PYCON", "PyCon Europe", "Dublin Convention Centre", Category.CONFERENCE)
    add_event(service, "FINAL", "Cup Final", "Wembley Stadium", Category.SPORTS)
    return service


def codes(service: EventService, criteria: EventSearchCriteria) -> list[str]:
    return [event.code for event in service.search(criteria)]


def test_search_by_name_is_a_case_insensitive_partial_match(service: EventService) -> None:
    assert codes(service, EventSearchCriteria(name="JAZZ")) == ["JAZZ"]


def test_search_by_venue_is_a_case_insensitive_partial_match(service: EventService) -> None:
    assert codes(service, EventSearchCriteria(venue="stadium")) == ["FINAL"]


def test_search_by_category_returns_only_that_category(service: EventService) -> None:
    assert codes(service, EventSearchCriteria(category=Category.CONFERENCE)) == ["PYCON"]
