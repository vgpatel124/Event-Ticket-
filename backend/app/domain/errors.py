class DomainError(Exception):
    pass


class EmailAlreadyRegisteredError(DomainError):
    pass
