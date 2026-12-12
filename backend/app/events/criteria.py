from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from app.domain.enums import Category

ONE_DAY = timedelta(days=1)


def start_of_day(day: date) -> datetime:
    return datetime.combine(day, time.min, tzinfo=UTC)


@dataclass(frozen=True)
class EventSearchCriteria:
    name: str | None = None
    venue: str | None = None
    category: Category | None = None
    date_from: date | None = None
    date_to: date | None = None
    min_price_cents: int | None = None
    max_price_cents: int | None = None

    def starts_from(self) -> datetime | None:
        if self.date_from is None:
            return None
        return start_of_day(self.date_from)

    def starts_before(self) -> datetime | None:
        if self.date_to is None:
            return None
        return start_of_day(self.date_to + ONE_DAY)
