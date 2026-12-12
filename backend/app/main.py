from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.error_handlers import register_error_handlers
from app.api.health import router as health_router
from app.auth.router import router as auth_router
from app.bookings.router import router as bookings_router
from app.core.clock import SystemClock
from app.core.config import Settings, get_settings
from app.db.session import create_db_engine, create_session_factory
from app.events.router import router as events_router

API_PREFIX = "/api"
API_TITLE = "Event Ticket Booking API"
API_VERSION = "0.1.0"


def create_app(settings: Settings | None = None) -> FastAPI:
    active_settings = settings or get_settings()
    engine = create_db_engine(active_settings.database_url, active_settings.database_pool)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        yield
        engine.dispose()

    app = FastAPI(title=API_TITLE, version=API_VERSION, lifespan=lifespan)
    app.state.settings = active_settings
    app.state.session_factory = create_session_factory(engine)
    app.state.clock = SystemClock()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(app)
    app.include_router(health_router, prefix=API_PREFIX)
    app.include_router(auth_router, prefix=API_PREFIX)
    app.include_router(events_router, prefix=API_PREFIX)
    app.include_router(bookings_router, prefix=API_PREFIX)
    return app
