"""SQLAlchemy database engine and declarative base configuration."""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase

from backend.app.core.config import settings


def build_engine(database_url: str | None = None):
    """Create SQLAlchemy engine supporting PostgreSQL and SQLite local/test mode."""
    url = database_url or settings.DATABASE_URL
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(
        url,
        connect_args=connect_args,
        pool_pre_ping=True,
        future=True,
    )


engine = build_engine()


class Base(DeclarativeBase):
    """Base declarative class for all ORM models."""
