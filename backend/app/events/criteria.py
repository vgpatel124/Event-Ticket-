from dataclasses import dataclass

from app.domain.enums import Category


@dataclass(frozen=True)
class EventSearchCriteria:
    name: str | None = None
    venue: str | None = None
    category: Category | None = None
