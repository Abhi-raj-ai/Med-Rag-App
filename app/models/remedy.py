
"""
This file defines the Remedy database model.

It stores each distinct remedy name from Kent Repertory.
The original remedy spelling is preserved.
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Remedy(Base):
    # Name of the PostgreSQL table.
    __tablename__ = "remedies"

    # Automatically generated unique ID for each remedy.
    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    # Original remedy name from the Kent dataset.
    # Unique prevents storing the same exact name multiple times.
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
    )
