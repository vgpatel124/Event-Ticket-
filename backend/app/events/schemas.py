from datetime import datetime
from typing import Annotated

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints

from app.domain.enums import Category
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
