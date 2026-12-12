from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException

from app.domain.errors import (
    AdminRequiredError,
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    DomainError,
    DuplicateEventCodeError,
    EmailAlreadyRegisteredError,
    EventAlreadyStartedError,
    EventHasBookingsError,
    EventNotFoundError,
    InsufficientSeatsError,
    InvalidCredentialsError,
    InvalidSeatCountError,
    InvalidTicketCountError,
    InvalidTokenError,
    NotBookingOwnerError,
)

VALIDATION_ERROR = "VALIDATION_ERROR"
INTERNAL_ERROR = "INTERNAL_ERROR"
INTERNAL_ERROR_MESSAGE = "Something went wrong. Please try again later."
HTTP_ERROR = "HTTP_ERROR"
HTTP_ERROR_CODES = {
    status.HTTP_404_NOT_FOUND: "NOT_FOUND",
    status.HTTP_405_METHOD_NOT_ALLOWED: "METHOD_NOT_ALLOWED",
}
REQUEST_LOCATIONS = {"body", "query", "path", "header", "cookie"}

ERROR_RESPONSES: dict[type[DomainError], tuple[int, str]] = {
    EmailAlreadyRegisteredError: (status.HTTP_409_CONFLICT, "EMAIL_ALREADY_REGISTERED"),
    InvalidCredentialsError: (status.HTTP_401_UNAUTHORIZED, "INVALID_CREDENTIALS"),
    InvalidTokenError: (status.HTTP_401_UNAUTHORIZED, "INVALID_TOKEN"),
    AdminRequiredError: (status.HTTP_403_FORBIDDEN, "ADMIN_REQUIRED"),
    DuplicateEventCodeError: (status.HTTP_409_CONFLICT, "DUPLICATE_EVENT_CODE"),
    EventNotFoundError: (status.HTTP_404_NOT_FOUND, "EVENT_NOT_FOUND"),
    EventAlreadyStartedError: (status.HTTP_400_BAD_REQUEST, "EVENT_ALREADY_STARTED"),
    InvalidTicketCountError: (status.HTTP_422_UNPROCESSABLE_CONTENT, "INVALID_TICKET_COUNT"),
    InsufficientSeatsError: (status.HTTP_409_CONFLICT, "INSUFFICIENT_SEATS"),
    InvalidSeatCountError: (status.HTTP_422_UNPROCESSABLE_CONTENT, "INVALID_SEAT_COUNT"),
    BookingNotFoundError: (status.HTTP_404_NOT_FOUND, "BOOKING_NOT_FOUND"),
    NotBookingOwnerError: (status.HTTP_403_FORBIDDEN, "NOT_BOOKING_OWNER"),
    BookingAlreadyCancelledError: (status.HTTP_409_CONFLICT, "BOOKING_ALREADY_CANCELLED"),
    EventHasBookingsError: (status.HTTP_409_CONFLICT, "EVENT_HAS_BOOKINGS"),
}

ERROR_HEADERS: dict[type[DomainError], dict[str, str]] = {
    InvalidTokenError: {"WWW-Authenticate": "Bearer"},
}


class ErrorResponse(BaseModel):
    error: str = Field(description="Machine readable error code in upper snake case.")
    message: str = Field(description="Human readable explanation of the error.")


def error_body(code: str, message: str) -> dict[str, str]:
    return ErrorResponse(error=code, message=message).model_dump()


def describe_location(location: tuple[int | str, ...]) -> str:
    parts = [str(part) for part in location if part not in REQUEST_LOCATIONS]
    return ".".join(parts) or "request"


def describe_validation_error(error: RequestValidationError) -> str:
    problems = [
        f"{describe_location(tuple(problem['loc']))}: {problem['msg']}"
        for problem in error.errors()
    ]
    return "; ".join(problems)


async def handle_domain_error(request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, DomainError)
    status_code, code = ERROR_RESPONSES[type(error)]
    return JSONResponse(
        status_code=status_code,
        content=error_body(code, error.message),
        headers=ERROR_HEADERS.get(type(error)),
    )


async def handle_validation_error(request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, RequestValidationError)
    message = describe_validation_error(error)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=error_body(VALIDATION_ERROR, message),
    )


async def handle_http_error(request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, HTTPException)
    code = HTTP_ERROR_CODES.get(error.status_code, HTTP_ERROR)
    return JSONResponse(
        status_code=error.status_code,
        content=error_body(code, str(error.detail)),
        headers=error.headers,
    )


async def handle_unexpected_error(request: Request, error: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_body(INTERNAL_ERROR, INTERNAL_ERROR_MESSAGE),
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, handle_domain_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(HTTPException, handle_http_error)
    app.add_exception_handler(Exception, handle_unexpected_error)
