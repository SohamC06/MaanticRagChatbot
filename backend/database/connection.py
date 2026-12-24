from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

import config
from database.models import Base

engine = create_engine(config.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(engine)


def init_db() -> None:
    """Create the extension, tables and indexes if missing (does not alter existing tables)."""
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        Base.metadata.create_all(conn)
