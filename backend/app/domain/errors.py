class DomainError(Exception):
    default_message = "The request could not be completed."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)


class EmailAlreadyRegisteredError(DomainError):
    default_message = "An account with this email already exists."


class InvalidCredentialsError(DomainError):
    default_message = "Email or password is incorrect."


class InvalidTokenError(DomainError):
    default_message = "The access token is missing, invalid or expired."


class AdminRequiredError(DomainError):
    default_message = "This action requires an administrator account."


class DuplicateEventCodeError(DomainError):
    default_message = "An event with this code already exists."


class EventNotFoundError(DomainError):
    default_message = "Event not found."


class InvalidTicketCountError(DomainError):
    default_message = "Tickets must be a whole number of at least 1."


class InsufficientSeatsError(DomainError):
    default_message = "Not enough seats are available for this booking."


class EventAlreadyStartedError(DomainError):
    default_message = "This event has already started."


class InvalidSeatCountError(DomainError):
    default_message = "Seats to add must be a whole number of at least 1."


class BookingNotFoundError(DomainError):
    default_message = "Booking not found."


class NotBookingOwnerError(DomainError):
    default_message = "Only the user who made this booking can cancel it."


class BookingAlreadyCancelledError(DomainError):
    default_message = "This booking is already cancelled."


class EventHasBookingsError(DomainError):
    default_message = "This event has confirmed bookings and cannot be deleted."
