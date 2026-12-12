from typing import Protocol

from sqlalchemy.orm import Session

from app.db.models import Booking


class BookingRepository(Protocol):
    def add(self, booking: Booking) -> Booking: ...

    def find_by_user(self, user_id: int) -> list[Booking]: ...


class SqlAlchemyBookingRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, booking: Booking) -> Booking:
        self.session.add(booking)
        self.session.flush()
        return booking

    def find_by_user(self, user_id: int) -> list[Booking]:
        raise NotImplementedError
