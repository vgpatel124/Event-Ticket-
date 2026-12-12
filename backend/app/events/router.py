from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_event_service
from app.api.error_handlers import ErrorResponse
from app.auth.dependencies import get_current_user, require_admin
from app.db.models import User
from app.events.schemas import (
    AddSeatsRequest,
    EventRequest,
    EventResponse,
    EventSearchQuery,
)
from app.events.service import EventService

router = APIRouter(
    prefix="/events",
    tags=["events"],
    responses={status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ErrorResponse}},
)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=EventResponse,
    summary="Create an event (admin only)",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_403_FORBIDDEN: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Code taken"},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ErrorResponse},
    },
)
def create_event(
    request: EventRequest,
    service: Annotated[EventService, Depends(get_event_service)],
    admin: Annotated[User, Depends(require_admin)],
) -> EventResponse:
    event = service.create_event(request.to_details())
    return EventResponse.model_validate(event)


@router.get(
    "",
    response_model=list[EventResponse],
    summary="List upcoming events",
    description="Events that start after now, soonest first.",
    responses={status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse}},
)
def list_events(
    service: Annotated[EventService, Depends(get_event_service)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[EventResponse]:
    return [EventResponse.model_validate(event) for event in service.list_upcoming()]


@router.get(
    "/search",
    response_model=list[EventResponse],
    summary="Search upcoming events",
    description="All filters are optional and combine with AND. Blank values are ignored.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ErrorResponse},
    },
)
def search_events(
    query: Annotated[EventSearchQuery, Query()],
    service: Annotated[EventService, Depends(get_event_service)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[EventResponse]:
    events = service.search(query.to_criteria())
    return [EventResponse.model_validate(event) for event in events]


@router.get(
    "/{event_id}",
    response_model=EventResponse,
    summary="Get one event",
    description="Used by the admin edit form to load the current values.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
    },
)
def get_event(
    event_id: int,
    service: Annotated[EventService, Depends(get_event_service)],
    user: Annotated[User, Depends(get_current_user)],
) -> EventResponse:
    return EventResponse.model_validate(service.get_event(event_id))


@router.put(
    "/{event_id}",
    response_model=EventResponse,
    summary="Update an event (admin only)",
    description="Replaces every field. Existing bookings keep the price they were booked at.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_403_FORBIDDEN: {"model": ErrorResponse},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Code taken"},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ErrorResponse},
    },
)
def update_event(
    event_id: int,
    request: EventRequest,
    service: Annotated[EventService, Depends(get_event_service)],
    admin: Annotated[User, Depends(require_admin)],
) -> EventResponse:
    event = service.update_event(event_id, request.to_details())
    return EventResponse.model_validate(event)


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an event (admin only)",
    description=(
        "Soft delete: the event is archived and hidden, its booking history is kept. "
        "Rejected with 409 while the event has confirmed bookings."
    ),
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_403_FORBIDDEN: {"model": ErrorResponse},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Has bookings"},
    },
)
def delete_event(
    event_id: int,
    service: Annotated[EventService, Depends(get_event_service)],
    admin: Annotated[User, Depends(require_admin)],
) -> None:
    service.archive_event(event_id)


@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse,
    summary="Add seats to an event (admin only)",
    description="Increases seats_available by the given number in one UPDATE.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_403_FORBIDDEN: {"model": ErrorResponse},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ErrorResponse},
    },
)
def add_seats(
    event_id: int,
    request: AddSeatsRequest,
    service: Annotated[EventService, Depends(get_event_service)],
    admin: Annotated[User, Depends(require_admin)],
) -> EventResponse:
    return EventResponse.model_validate(service.add_seats(event_id, request.seats))
