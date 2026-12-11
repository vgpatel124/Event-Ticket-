from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

MINIMUM_SECRET_LENGTH = 32


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(
        default="sqlite:///./event_booking.db",
        description="SQLAlchemy URL of the SQLite database file.",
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


@lru_cache
def get_settings() -> Settings:
    return Settings()
