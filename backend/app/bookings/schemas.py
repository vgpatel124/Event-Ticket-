from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.domain.enums import BookingStatus


class BookingRequest(BaseModel):
    tickets: StrictInt = Field(ge=1, description="Whole number of tickets, at least 1.")


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    tickets: int
    unit_price_cents: int = Field(description="Ticket price in cents at the time of booking.")
    total_price_cents: int = Field(description="unit_price_cents x tickets, stored at booking.")
    status: BookingStatus
    booked_at: datetime = Field(description="When the booking was made, in UTC.")
    cancelled_at: datetime | None = Field(description="When it was cancelled, in UTC.")
