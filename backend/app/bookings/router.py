from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_booking_service
from app.api.error_handlers import ErrorResponse
from app.auth.dependencies import get_current_user
from app.bookings.schemas import BookingRequest, BookingResponse, MyBookingResponse
from app.bookings.service import BookingService
from app.db.models import User

router = APIRouter(
    tags=["bookings"],
    responses={status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ErrorResponse}},
)


@router.post(
    "/events/{event_id}/book",
    status_code=status.HTTP_201_CREATED,
    response_model=BookingResponse,
    summary="Book tickets for an event",
    description="Takes the seats and stores the booking with the current ticket price.",
    responses={
        status.HTTP_400_BAD_REQUEST: {"model": ErrorResponse, "description": "Event started"},
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Not enough seats"},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ErrorResponse},
    },
)
def book_tickets(
    event_id: int,
    request: BookingRequest,
    service: Annotated[BookingService, Depends(get_booking_service)],
    user: Annotated[User, Depends(get_current_user)],
) -> BookingResponse:
    booking = service.book_tickets(user_id=user.id, event_id=event_id, tickets=request.tickets)
    return BookingResponse.model_validate(booking)


@router.get(
    "/bookings/me",
    response_model=list[MyBookingResponse],
    summary="List my bookings",
    description="Confirmed and cancelled bookings of the logged in user, newest first.",
    responses={status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse}},
)
def list_my_bookings(
    service: Annotated[BookingService, Depends(get_booking_service)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[MyBookingResponse]:
    return [MyBookingResponse.model_validate(booking) for booking in service.list_bookings(user.id)]


@router.post(
    "/bookings/{booking_id}/cancel",
    response_model=BookingResponse,
    summary="Cancel my booking",
    description="Only the owner, only before the event starts. Seats go back to the event.",
    responses={
        status.HTTP_400_BAD_REQUEST: {"model": ErrorResponse, "description": "Event started"},
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_403_FORBIDDEN: {"model": ErrorResponse, "description": "Not the owner"},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Already cancelled"},
    },
)
def cancel_booking(
    booking_id: int,
    service: Annotated[BookingService, Depends(get_booking_service)],
    user: Annotated[User, Depends(get_current_user)],
) -> BookingResponse:
    booking = service.cancel_booking(user_id=user.id, booking_id=booking_id)
    return BookingResponse.model_validate(booking)
