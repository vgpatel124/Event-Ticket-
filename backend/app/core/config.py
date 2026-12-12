from enum import StrEnum
from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

MINIMUM_SECRET_LENGTH = 32
POSTGRES_DRIVER_SCHEME = "postgresql+psycopg://"
HOSTED_POSTGRES_SCHEMES = ("postgres://", "postgresql://")


class DatabasePool(StrEnum):
    PERSISTENT = "persistent"
    SERVERLESS = "serverless"


def use_psycopg_driver(url: str) -> str:
    for scheme in HOSTED_POSTGRES_SCHEMES:
        if url.startswith(scheme):
            return POSTGRES_DRIVER_SCHEME + url.removeprefix(scheme)
    return url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(
        default="sqlite:///./event_booking.db",
        description="SQLAlchemy URL: a SQLite file locally, PostgreSQL in production.",
    )
    database_pool: DatabasePool = Field(
        default=DatabasePool.PERSISTENT,
        description="PostgreSQL pooling: persistent keeps connections open, "
        "serverless leaves pooling to the host.",
    )
    jwt_secret: str = Field(
        min_length=MINIMUM_SECRET_LENGTH,
        description="Secret used to sign JWT access tokens.",
    )
    access_token_expire_minutes: int = Field(
        default=60,
        gt=0,
        description="Minutes before an access token expires.",
    )
    bcrypt_rounds: int = Field(
        default=12,
        ge=4,
        le=31,
        description="bcrypt cost factor used when hashing passwords.",
    )
    cors_origins: list[str] = Field(
        default=["http://localhost:5173"],
        description="Origins allowed to call the API from a browser.",
    )
    admin_name: str = Field(
        default="Administrator",
        description="Display name of the admin created by scripts/seed_admin.py.",
    )
    admin_email: str | None = Field(
        default=None,
        description="Email of the admin created by scripts/seed_admin.py.",
    )
    admin_password: str | None = Field(
        default=None,
        description="Password of the admin created by scripts/seed_admin.py.",
    )

    @field_validator("database_url")
    @classmethod
    def use_psycopg_for_postgres(cls, url: str) -> str:
        return use_psycopg_driver(url)


@lru_cache
def get_settings() -> Settings:
    return Settings()
