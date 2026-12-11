from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

from app.domain.enums import Role

MINIMUM_PASSWORD_LENGTH = 8
MAXIMUM_PASSWORD_BYTES = 72
MAXIMUM_NAME_LENGTH = 100

Name = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=MAXIMUM_NAME_LENGTH),
]


class RegisterRequest(BaseModel):
    name: Name = Field(description="Display name of the user.")
    email: EmailStr = Field(description="Email address used to log in. Stored in lowercase.")
    password: str = Field(
        min_length=MINIMUM_PASSWORD_LENGTH,
        description="At least 8 characters and at most 72 bytes.",
    )

    @field_validator("password")
    @classmethod
    def check_password_bytes(cls, password: str) -> str:
        if len(password.encode("utf-8")) > MAXIMUM_PASSWORD_BYTES:
            raise ValueError(f"must be at most {MAXIMUM_PASSWORD_BYTES} bytes")
        return password


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: Role


class LoginRequest(BaseModel):
    email: str = Field(min_length=1, description="Email address the account was registered with.")
    password: str = Field(min_length=1, description="Account password.")


class TokenResponse(BaseModel):
    access_token: str = Field(description="JWT to send as 'Authorization: Bearer <token>'.")
    token_type: Literal["bearer"] = Field(default="bearer", description="Always bearer.")
    user: UserResponse = Field(description="The user the token belongs to.")
