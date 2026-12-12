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

    def find_by_code(self, code: str) -> Event | None:
        return next((event for event in self.events if event.code == code), None)

    def add(self, event: Event) -> Event:
        event.id = len(self.events) + 1
        self.events.append(event)
        return event
