from datetime import datetime
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Event
from app.events.criteria import EventSearchCriteria


class EventRepository(Protocol):
    def find_by_id(self, event_id: int) -> Event | None: ...

    def find_upcoming(self, now: datetime) -> list[Event]: ...

    def search(self, criteria: EventSearchCriteria, now: datetime) -> list[Event]: ...

    def find_by_code(self, code: str) -> Event | None: ...

    def add(self, event: Event) -> Event: ...

    def save(self, event: Event) -> Event: ...


class SqlAlchemyEventRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_id(self, event_id: int) -> Event | None:
        query = select(Event).where(Event.id == event_id, Event.deleted_at.is_(None))
        return self.session.scalars(query).one_or_none()

    def find_upcoming(self, now: datetime) -> list[Event]:
        query = (
            select(Event)
            .where(Event.starts_at > now, Event.deleted_at.is_(None))
            .order_by(Event.starts_at, Event.id)
        )
        return list(self.session.scalars(query))

    def find_by_code(self, code: str) -> Event | None:
        return self.session.scalars(select(Event).where(Event.code == code)).one_or_none()

    def add(self, event: Event) -> Event:
        self.session.add(event)
        self.session.commit()
        return event

    def save(self, event: Event) -> Event:
        self.session.commit()
        return event

    def search(self, criteria: EventSearchCriteria, now: datetime) -> list[Event]:
        query = (
            select(Event)
            .where(Event.starts_at > now, Event.deleted_at.is_(None))
            .order_by(Event.starts_at, Event.id)
        )
        if criteria.name:
            query = query.where(Event.name.icontains(criteria.name, autoescape=True))
        if criteria.venue:
            query = query.where(Event.venue.icontains(criteria.venue, autoescape=True))
        if criteria.category is not None:
            query = query.where(Event.category == criteria.category)
        return list(self.session.scalars(query))
