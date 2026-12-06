"""Database engine, session factory, declarative Base and the get_db dependency."""

from collections.abc import Iterator

import logging

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings

_settings = get_settings()
_is_sqlite = _settings.database_url.startswith("sqlite")

engine = create_engine(
    _settings.database_url,
    connect_args={"check_same_thread": False} if _is_sqlite else {},
)

if _is_sqlite:

    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, _record) -> None:
        # SQLite ignores ON DELETE CASCADE unless foreign keys are switched on per connection.
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


logger = logging.getLogger(__name__)


def init_db() -> None:
    """Create all tables (Phase 1: create_all; Alembic migrations come later), then add any new nullable columns
    to tables that already exist (Phase F5), so an existing database keeps working after a model gains a column."""
    import app.models  # noqa: F401  (registers every model on Base.metadata)

    Base.metadata.create_all(engine)
    add_missing_columns()


def add_missing_columns() -> list[str]:
    """ALTER TABLE ... ADD COLUMN for model columns the database doesn't have yet.

    Only nullable columns or columns with a plain default are added (that's all SQLite allows without rebuilding
    the table). Anything else still needs a fresh database. Returns "table.column" for each column added.
    """
    added: list[str] = []
    existing_tables = set(inspect(engine).get_table_names())
    with engine.begin() as conn:
        for table in Base.metadata.sorted_tables:
            if table.name not in existing_tables:
                continue
            have = {c["name"] for c in inspect(conn).get_columns(table.name)}
            for column in table.columns:
                if column.name in have:
                    continue
                default = column.default.arg if column.default is not None and column.default.is_scalar else None
                if not column.nullable and default is None:
                    logger.warning("Column %s.%s is missing and can't be added in place: rebuild the database",
                                   table.name, column.name)
                    continue
                kind = column.type.compile(dialect=engine.dialect)
                literal = f" DEFAULT {default!r}" if isinstance(default, (int, float)) else (
                    f" DEFAULT '{default}'" if isinstance(default, str) else "")
                conn.execute(text(f'ALTER TABLE "{table.name}" ADD COLUMN "{column.name}" {kind}{literal}'))
                added.append(f"{table.name}.{column.name}")
    if added:
        logger.info("Added new columns to the existing database: %s", ", ".join(added))
    return added


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
