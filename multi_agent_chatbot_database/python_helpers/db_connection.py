"""
Helper utilities for connecting FastAPI backend to this PostgreSQL database.

This module is optional but provided to ensure a consistent configuration interface.
"""

import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


# PUBLIC_INTERFACE
def get_database_url_from_env() -> str:
    """Builds a SQLAlchemy-compatible DATABASE_URL from environment variables if DATABASE_URL is not set.

    Priority:
    1) DATABASE_URL (complete URL, e.g., postgresql+psycopg://user:pass@host:5432/db)
    2) Construct from POSTGRES_* variables:
       POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD

    Returns:
        str: The resolved database URL.
    """
    url = os.getenv("DATABASE_URL")
    if url:
        return url

    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "multi_agent_chatbot")
    user = os.getenv("POSTGRES_USER", "chatbot_user")
    pwd = os.getenv("POSTGRES_PASSWORD", "changeme")
    return f"postgresql+psycopg://{user}:{pwd}@{host}:{port}/{db}"


DATABASE_URL = get_database_url_from_env()
_engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)
_SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


# PUBLIC_INTERFACE
def get_db() -> Generator:
    """FastAPI dependency that yields a SQLAlchemy session."""
    db = _SessionLocal()
    try:
        yield db
    finally:
        db.close()
