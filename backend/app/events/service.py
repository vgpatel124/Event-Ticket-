from dataclasses import dataclass
from datetime import datetime

from app.core.clock import Clock
from app.db.models import Event
from app.domain.enums import Category
from app.events.repository import EventRepository


@dataclass(frozen=True)
class EventDetails:
    code: str
    name: str
    venue: str
    category: Category
    starts_at: datetime
    ticket_price_cents: int
    seats_available: int


class EventService:
    def __init__(self, events: EventRepository, clock: Clock) -> None:
        self.events = events
        self.clock = clock

    def create_event(self, details: EventDetails) -> Event:
        raise NotImplementedError
