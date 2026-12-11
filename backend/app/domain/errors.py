class DomainError(Exception):
    default_message = "The request could not be completed."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)


class EmailAlreadyRegisteredError(DomainError):
    default_message = "An account with this email already exists."
