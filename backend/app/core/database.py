"""
SQLAlchemy engine + session factory.

Django parallel:
  DATABASES in settings.py  →  create_engine(settings.database_url)
  request using ORM         →  SessionLocal / get_db() via Depends
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


class Base(DeclarativeBase):
    """Base class for all ORM models (like django.db.models.Model)."""


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency — yields a DB session, closes it after the request.

    Usage:  db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
