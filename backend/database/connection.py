"""Create the PostgreSQL engine and provide database sessions to the rest of the app."""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

import config
from database.models import Base

# create_engine builds a connection pool; pool_pre_ping avoids reusing a dead database connection.
engine = create_engine(config.DATABASE_URL, pool_pre_ping=True)
# SessionLocal is a factory that creates a new SQLAlchemy session for each unit of work.
SessionLocal = sessionmaker(engine)


def init_db() -> None:
    """Create the extension, tables and indexes if missing (does not alter existing tables)."""
    with engine.begin() as conn:
        # pgvector adds the vector data type and similarity-search operations to PostgreSQL.
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        # SQLAlchemy compares its Python models with PostgreSQL and creates anything missing.
        Base.metadata.create_all(conn)
