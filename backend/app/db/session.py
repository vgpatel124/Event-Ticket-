from sqlalchemy import Engine, create_engine, event, make_url
from sqlalchemy.engine.interfaces import DBAPIConnection
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import ConnectionPoolEntry, NullPool

from app.core.config import DatabasePool

SQLITE = "sqlite"
ENABLE_FOREIGN_KEYS = "PRAGMA foreign_keys=ON"
BUSY_TIMEOUT_MILLISECONDS = 10_000


def configure_sqlite_connection(connection: DBAPIConnection, record: ConnectionPoolEntry) -> None:
    cursor = connection.cursor()
    cursor.execute(ENABLE_FOREIGN_KEYS)
    cursor.execute(f"PRAGMA busy_timeout={BUSY_TIMEOUT_MILLISECONDS}")
    cursor.close()


def is_sqlite(database_url: str) -> bool:
    return make_url(database_url).get_backend_name() == SQLITE


def create_postgres_engine(database_url: str, pool: DatabasePool) -> Engine:
    if pool is DatabasePool.SERVERLESS:
        return create_engine(
            database_url, poolclass=NullPool, connect_args={"prepare_threshold": None}
        )
    return create_engine(database_url, pool_pre_ping=True)


def create_db_engine(database_url: str, pool: DatabasePool = DatabasePool.PERSISTENT) -> Engine:
    if not is_sqlite(database_url):
        return create_postgres_engine(database_url, pool)
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
    event.listen(engine, "connect", configure_sqlite_connection)
    return engine


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)
