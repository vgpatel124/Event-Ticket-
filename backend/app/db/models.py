from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.types import UtcDateTime
from app.domain.enums import BookingStatus, Category, Role

NAME_LENGTH = 100
EMAIL_LENGTH = 320
PASSWORD_HASH_LENGTH = 60
ROLE_LENGTH = 20
EVENT_CODE_LENGTH = 50
EVENT_NAME_LENGTH = 200
VENUE_LENGTH = 200
CATEGORY_LENGTH = 20
STATUS_LENGTH = 20


def enum_values(enum_type: type[StrEnum]) -> list[str]:
    return [member.value for member in enum_type]


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(NAME_LENGTH))
    email: Mapped[str] = mapped_column(String(EMAIL_LENGTH), unique=True)
    password_hash: Mapped[str] = mapped_column(String(PASSWORD_HASH_LENGTH))
    role: Mapped[Role] = mapped_column(
        Enum(Role, native_enum=False, length=ROLE_LENGTH, values_callable=enum_values)
    )


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint("seats_available >= 0", name="ck_events_seats_available_not_negative"),
        CheckConstraint("ticket_price_cents >= 0", name="ck_events_ticket_price_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(EVENT_CODE_LENGTH), unique=True)
    name: Mapped[str] = mapped_column(String(EVENT_NAME_LENGTH))
    venue: Mapped[str] = mapped_column(String(VENUE_LENGTH))
    category: Mapped[Category] = mapped_column(
        Enum(Category, native_enum=False, length=CATEGORY_LENGTH, values_callable=enum_values)
    )
    starts_at: Mapped[datetime] = mapped_column(UtcDateTime(), index=True)
    ticket_price_cents: Mapped[int]
    seats_available: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(UtcDateTime())
    updated_at: Mapped[datetime] = mapped_column(UtcDateTime())
    deleted_at: Mapped[datetime | None] = mapped_column(UtcDateTime())


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("tickets >= 1", name="ck_bookings_tickets_at_least_one"),
        CheckConstraint("total_price_cents >= 0", name="ck_bookings_total_price_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    tickets: Mapped[int]
    unit_price_cents: Mapped[int]
    total_price_cents: Mapped[int]
    status: Mapped[BookingStatus] = mapped_column(
        Enum(BookingStatus, native_enum=False, length=STATUS_LENGTH, values_callable=enum_values)
    )
    booked_at: Mapped[datetime] = mapped_column(UtcDateTime())
    cancelled_at: Mapped[datetime | None] = mapped_column(UtcDateTime())
    event: Mapped[Event] = relationship(lazy="joined")


__all__ = ["Base", "Booking", "Event", "User"]
