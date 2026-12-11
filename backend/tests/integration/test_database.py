from sqlalchemy import text

from app.core.config import Settings
from app.db.session import create_db_engine


def test_every_connection_enforces_foreign_keys(settings: Settings) -> None:
    engine = create_db_engine(settings.database_url)

    with engine.connect() as connection:
        foreign_keys = connection.execute(text("PRAGMA foreign_keys")).scalar_one()

    engine.dispose()
    assert foreign_keys == 1
