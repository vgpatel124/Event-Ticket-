from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_auth_service
from app.api.error_handlers import ErrorResponse
from app.auth.schemas import RegisterRequest, UserResponse
from app.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=UserResponse,
    summary="Register a new user account",
    description="Creates a user with the role user. A role sent in the body is ignored.",
    responses={
        status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Email taken"},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ErrorResponse},
    },
)
def register(
    request: RegisterRequest,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> UserResponse:
    user = service.register(name=request.name, email=request.email, password=request.password)
    return UserResponse.model_validate(user)
