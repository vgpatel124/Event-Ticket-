from datetime import datetime
from typing import Protocol

from sqlalchemy import CursorResult, select, update
from sqlalchemy.orm import Session

from app.db.models import Booking
from app.domain.enums import BookingStatus


class BookingRepository(Protocol):
    def add(self, booking: Booking) -> Booking: ...

    def find_by_user(self, user_id: int) -> list[Booking]: ...

    def find_by_id(self, booking_id: int) -> Booking | None: ...

    def cancel(self, booking_id: int, cancelled_at: datetime) -> bool: ...


class SqlAlchemyBookingRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, booking: Booking) -> Booking:
        self.session.add(booking)
        self.session.flush()
        return booking

    def find_by_user(self, user_id: int) -> list[Booking]:
        query = (
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(self.session.scalars(query))

    def find_by_id(self, booking_id: int) -> Booking | None:
        return self.session.get(Booking, booking_id)

    def cancel(self, booking_id: int, cancelled_at: datetime) -> bool:
        statement = (
            update(Booking)
            .where(Booking.id == booking_id, Booking.status == BookingStatus.CONFIRMED)
            .values(status=BookingStatus.CANCELLED, cancelled_at=cancelled_at)
            .execution_options(synchronize_session="fetch")
        )
        result = self.session.execute(statement)
        return isinstance(result, CursorResult) and result.rowcount == 1
