import sys

from app.auth.service import AuthService
from app.core.clock import SystemClock
from app.core.config import Settings, get_settings
from app.core.security import BcryptPasswordHasher
from app.core.tokens import JwtTokenService
from app.db.session import create_db_engine, create_session_factory
from app.domain.errors import EmailAlreadyRegisteredError
from app.users.repository import SqlAlchemyUserRepository

SUCCESS = 0
FAILURE = 1
MISSING_SETTINGS_MESSAGE = "Set ADMIN_EMAIL and ADMIN_PASSWORD before seeding the admin."
NOT_ADMIN_MESSAGE = "{email} is already registered as a normal user; it was not promoted."


def build_auth_service(settings: Settings, users: SqlAlchemyUserRepository) -> AuthService:
    tokens = JwtTokenService(
        secret=settings.jwt_secret,
        expire_minutes=settings.access_token_expire_minutes,
        clock=SystemClock(),
    )
    hasher = BcryptPasswordHasher(rounds=settings.bcrypt_rounds)
    return AuthService(users=users, hasher=hasher, tokens=tokens)


def run(settings: Settings) -> int:
    if not settings.admin_email or not settings.admin_password:
        print(MISSING_SETTINGS_MESSAGE, file=sys.stderr)
        return FAILURE
    engine = create_db_engine(settings.database_url)
    try:
        with create_session_factory(engine)() as session:
            service = build_auth_service(settings, SqlAlchemyUserRepository(session))
            admin = service.ensure_admin(
                name=settings.admin_name,
                email=settings.admin_email,
                password=settings.admin_password,
            )
    except EmailAlreadyRegisteredError:
        print(NOT_ADMIN_MESSAGE.format(email=settings.admin_email), file=sys.stderr)
        return FAILURE
    finally:
        engine.dispose()
    print(f"Admin ready: {admin.email}")
    return SUCCESS


def main() -> int:
    return run(get_settings())


if __name__ == "__main__":
    raise SystemExit(main())
