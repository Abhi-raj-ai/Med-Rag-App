
"""
This file defines the common base class for Med AI database models.

All SQLAlchemy models will inherit from Base.
Alembic uses Base.metadata to discover our database tables.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    # All database models will inherit from this class.
    pass
