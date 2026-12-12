from typing import Protocol

from sqlalchemy.orm import Session

from app.db.models import Event


class EventRepository(Protocol):
    def find_by_code(self, code: str) -> Event | None: ...

    def add(self, event: Event) -> Event: ...


class SqlAlchemyEventRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_code(self, code: str) -> Event | None:
        raise NotImplementedError

    def add(self, event: Event) -> Event:
        raise NotImplementedError
