from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.domain.enums import Role

NAME_LENGTH = 100
EMAIL_LENGTH = 320
PASSWORD_HASH_LENGTH = 60
ROLE_LENGTH = 20


def enum_values(enum_type: type[Role]) -> list[str]:
    return [member.value for member in enum_type]


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(NAME_LENGTH))
    email: Mapped[str] = mapped_column(String(EMAIL_LENGTH), unique=True)
    password_hash: Mapped[str] = mapped_column(String(PASSWORD_HASH_LENGTH))
    role: Mapped[Role] = mapped_column(
        Enum(Role, native_enum=False, length=ROLE_LENGTH, values_callable=enum_values)
    )


__all__ = ["Base", "User"]
