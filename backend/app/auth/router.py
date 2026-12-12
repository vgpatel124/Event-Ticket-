from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_auth_service
from app.api.error_handlers import ErrorResponse
from app.auth.dependencies import get_current_user
from app.auth.schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.auth.service import AuthService
from app.db.models import User

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
    responses={status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ErrorResponse}},
)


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


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Log in and receive a JWT access token",
    description="Returns the same 401 for an unknown email and a wrong password.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse, "description": "Bad credentials"},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ErrorResponse},
    },
)
def login(
    request: LoginRequest,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenResponse:
    result = service.login(email=request.email, password=request.password)
    user = UserResponse.model_validate(result.user)
    return TokenResponse(access_token=result.access_token, user=user)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get the logged in user",
    description="Returns the user the bearer token belongs to. Used to restore a session.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse, "description": "Bad token"},
    },
)
def me(user: Annotated[User, Depends(get_current_user)]) -> UserResponse:
    return UserResponse.model_validate(user)
