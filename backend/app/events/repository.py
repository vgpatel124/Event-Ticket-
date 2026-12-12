from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Event


class EventRepository(Protocol):
    def find_by_code(self, code: str) -> Event | None: ...

    def add(self, event: Event) -> Event: ...


class SqlAlchemyEventRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_code(self, code: str) -> Event | None:
        return self.session.scalars(select(Event).where(Event.code == code)).one_or_none()

    def add(self, event: Event) -> Event:
        self.session.add(event)
        self.session.commit()
        return event
