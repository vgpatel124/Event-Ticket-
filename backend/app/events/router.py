from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_event_service
from app.api.error_handlers import ErrorResponse
from app.auth.dependencies import require_admin
from app.db.models import User
from app.events.schemas import EventRequest, EventResponse
from app.events.service import EventService

router = APIRouter(prefix="/events", tags=["events"])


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
