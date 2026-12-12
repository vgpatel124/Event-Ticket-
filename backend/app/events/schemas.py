from datetime import date, datetime
from typing import Annotated, Self

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.domain.enums import Category
from app.events.criteria import EventSearchCriteria
from app.events.service import EventDetails

MAXIMUM_CODE_LENGTH = 50
MAXIMUM_TEXT_LENGTH = 200

Code = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAXIMUM_CODE_LENGTH)
]
Text = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAXIMUM_TEXT_LENGTH)
]


class EventRequest(BaseModel):
    code: Code = Field(description="Unique event code, for example JAZZ-2026.")
    name: Text = Field(description="Event name.")
    venue: Text = Field(description="Where the event takes place.")
    category: Category = Field(description="One of concert, conference, sports, theatre.")
    starts_at: AwareDatetime = Field(
        description="Start time in ISO 8601 with a timezone. Stored and returned in UTC."
    )
    ticket_price_cents: int = Field(ge=0, description="Ticket price in integer cents.")
    seats_available: int = Field(ge=0, description="Seats that can still be booked.")

    def to_details(self) -> EventDetails:
        return EventDetails(**self.model_dump())


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: Category
    starts_at: datetime = Field(description="Start time in UTC.")
    ticket_price_cents: int = Field(description="Ticket price in integer cents.")
    seats_available: int


def is_reversed(lowest: int | None, highest: int | None) -> bool:
    return lowest is not None and highest is not None and lowest > highest


class EventSearchQuery(BaseModel):
    name: str | None = Field(default=None, description="Part of the event name, any case.")
    venue: str | None = Field(default=None, description="Part of the venue, any case.")
    category: Category | None = Field(default=None, description="Exact category.")
    date_from: date | None = Field(
        default=None, description="Earliest start date (UTC), inclusive. Format YYYY-MM-DD."
    )
    date_to: date | None = Field(
        default=None, description="Latest start date (UTC), inclusive of the whole day."
    )
    min_price: int | None = Field(
        default=None, ge=0, description="Lowest ticket price in cents, inclusive."
    )
    max_price: int | None = Field(
        default=None, ge=0, description="Highest ticket price in cents, inclusive."
    )

    @field_validator("*", mode="before")
    @classmethod
    def treat_blank_as_missing(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @model_validator(mode="after")
    def check_ranges(self) -> Self:
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError("date_from must be on or before date_to")
        if is_reversed(self.min_price, self.max_price):
            raise ValueError("min_price must be less than or equal to max_price")
        return self

    def to_criteria(self) -> EventSearchCriteria:
        return EventSearchCriteria(
            name=self.name,
            venue=self.venue,
            category=self.category,
            date_from=self.date_from,
            date_to=self.date_to,
            min_price_cents=self.min_price,
            max_price_cents=self.max_price,
        )


class AddSeatsRequest(BaseModel):
    seats: StrictInt = Field(ge=1, description="Whole number of seats to add, at least 1.")
