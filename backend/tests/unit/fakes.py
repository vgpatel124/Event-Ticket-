from datetime import datetime

from app.db.models import Event, User


class InMemoryUserRepository:
    def __init__(self) -> None:
        self.users: list[User] = []

    def find_by_id(self, user_id: int) -> User | None:
        return next((user for user in self.users if user.id == user_id), None)

    def find_by_email(self, email: str) -> User | None:
        return next((user for user in self.users if user.email == email), None)

    def add(self, user: User) -> User:
        user.id = len(self.users) + 1
        self.users.append(user)
        return user


class InMemoryEventRepository:
    def __init__(self) -> None:
        self.events: list[Event] = []

    def find_by_id(self, event_id: int) -> Event | None:
        return next(
            (event for event in self.events if event.id == event_id and event.deleted_at is None),
            None,
        )

    def find_upcoming(self, now: datetime) -> list[Event]:
        upcoming = [
            event for event in self.events if event.starts_at > now and event.deleted_at is None
        ]
        return sorted(upcoming, key=lambda event: event.starts_at)

    def find_by_code(self, code: str) -> Event | None:
        return next((event for event in self.events if event.code == code), None)

    def add(self, event: Event) -> Event:
        event.id = len(self.events) + 1
        self.events.append(event)
        return event

    def save(self, event: Event) -> Event:
        return event
