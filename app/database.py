"""SQLAlchemy database engine and session management."""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


def get_database_url() -> str:
    """Return the PostgreSQL connection URL from environment variables."""
    return os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg://admin:admin123@db:5432/UserDetails",
    )


engine = create_engine(get_database_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Yield a database session per request and close it cleanly."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
