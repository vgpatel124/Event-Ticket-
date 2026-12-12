from dataclasses import dataclass
from datetime import date, datetime

from app.domain.enums import Category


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
        return None

    def starts_before(self) -> datetime | None:
        return None
