import sys
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.auth.service import AuthService
from app.core.clock import Clock, SystemClock
from app.core.config import Settings, get_settings
from app.db.session import create_db_engine, create_session_factory
from app.domain.enums import Category
from app.domain.errors import DuplicateEventCodeError, EmailAlreadyRegisteredError
from app.events.repository import SqlAlchemyEventRepository
from app.events.service import EventDetails, EventService
from app.users.repository import SqlAlchemyUserRepository
from scripts.seed_admin import build_auth_service

SUCCESS = 0
FAILURE = 1
EVENING_HOUR = 19

ADMIN_NAME = "Demo Admin"
ADMIN_EMAIL = "admin@encore.test"
ADMIN_PASSWORD = "Admin123!"
USER_NAME = "Demo User"
USER_EMAIL = "user@encore.test"
USER_PASSWORD = "User123!"
ADMIN_NOT_PROMOTED_MESSAGE = "{email} is already a normal user; it was not promoted."


@dataclass(frozen=True)
class SampleEvent:
    code: str
    name: str
    venue: str
    category: Category
    days_ahead: int
    price_cents: int
    seats: int


SAMPLE_EVENTS = (
    SampleEvent(
        "DEMO-JAZZ", "Late Night Jazz Session", "Blue Note Hall", Category.CONCERT, 3, 2500, 120
    ),
    SampleEvent(
        "DEMO-HAMLET", "Hamlet Under the Stars", "Open Air Theatre", Category.THEATRE, 5, 3500, 60
    ),
    SampleEvent("DEMO-DERBY", "City Derby", "Riverside Stadium", Category.SPORTS, 8, 4000, 500),
    SampleEvent("DEMO-DEVCONF", "DevConf", "Expo Centre", Category.CONFERENCE, 12, 9900, 4),
    SampleEvent("DEMO-SYNTH", "Synthwave Live", "The Warehouse", Category.CONCERT, 20, 4500, 300),
    SampleEvent(
        "DEMO-AISUMMIT",
        "AI Product Summit",
        "Harbour Convention Centre",
        Category.CONFERENCE,
        30,
        0,
        80,
    ),
)


def evening(clock: Clock, days_ahead: int) -> datetime:
    day = clock.now() + timedelta(days=days_ahead)
    return day.replace(hour=EVENING_HOUR, minute=0, second=0, microsecond=0)


def seed_accounts(auth: AuthService) -> None:
    auth.ensure_admin(name=ADMIN_NAME, email=ADMIN_EMAIL, password=ADMIN_PASSWORD)
    try:
        auth.register(name=USER_NAME, email=USER_EMAIL, password=USER_PASSWORD)
    except EmailAlreadyRegisteredError:
        return


def seed_events(events: EventService, clock: Clock) -> None:
    for sample in SAMPLE_EVENTS:
        details = EventDetails(
            code=sample.code,
            name=sample.name,
            venue=sample.venue,
            category=sample.category,
            starts_at=evening(clock, sample.days_ahead),
            ticket_price_cents=sample.price_cents,
            seats_available=sample.seats,
        )
        try:
            events.create_event(details)
        except DuplicateEventCodeError:
            continue


def seed(session: Session, settings: Settings, clock: Clock) -> None:
    seed_accounts(build_auth_service(settings, SqlAlchemyUserRepository(session)))
    seed_events(EventService(SqlAlchemyEventRepository(session), clock), clock)


def run(settings: Settings, clock: Clock) -> int:
    engine = create_db_engine(settings.database_url)
    try:
        with create_session_factory(engine)() as session:
            seed(session, settings, clock)
    except EmailAlreadyRegisteredError:
        print(ADMIN_NOT_PROMOTED_MESSAGE.format(email=ADMIN_EMAIL), file=sys.stderr)
        return FAILURE
    finally:
        engine.dispose()
    print(f"Demo data ready: {ADMIN_EMAIL} (admin), {USER_EMAIL} (user)")
    return SUCCESS


def main() -> int:
    return run(get_settings(), SystemClock())


if __name__ == "__main__":
    raise SystemExit(main())
