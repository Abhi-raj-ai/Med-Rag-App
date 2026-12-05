
"""
This file creates the SQLAlchemy database engine.
The engine manages communication between Med AI and PostgreSQL.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


# Create the database engine using our PostgreSQL settings.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
)


# Create a reusable factory for database sessions.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)
