"""SQLAlchemy ORM models."""

from sqlalchemy import Column, DateTime, Integer, String, func

from app.database import Base


class User(Base):
    """Registered user record."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
