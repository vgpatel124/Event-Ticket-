from typing import Protocol

from sqlalchemy.orm import Session

from app.db.models import Booking


class BookingRepository(Protocol):
    def add(self, booking: Booking) -> Booking: ...


class SqlAlchemyBookingRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, booking: Booking) -> Booking:
        raise NotImplementedError
