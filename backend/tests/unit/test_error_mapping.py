import inspect

from app.api.error_handlers import ERROR_RESPONSES
from app.domain import errors
from app.domain.errors import DomainError


def domain_errors() -> set[type[DomainError]]:
    return {
        member
        for _, member in inspect.getmembers(errors, inspect.isclass)
        if issubclass(member, DomainError) and member is not DomainError
    }


def test_every_domain_error_has_an_http_status_and_code() -> None:
    assert domain_errors() <= set(ERROR_RESPONSES)


def test_every_error_code_is_unique_upper_snake_case() -> None:
    codes = [code for _, code in ERROR_RESPONSES.values()]

    assert len(codes) == len(set(codes))
    assert all(code == code.upper() and " " not in code for code in codes)
