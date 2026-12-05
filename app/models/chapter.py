
"""
This file defines the Chapter database model.

It stores Kent Repertory chapter information
and preserves the original chapter-level metadata.
"""

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Chapter(Base):
    # Name of the PostgreSQL table.
    __tablename__ = "chapters"

    # Unique ID for each chapter.
    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    # Name of the Kent chapter, such as Mind or Head.
    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    # Name of the original JSON file.
    # Each source file should be registered only once.
    source_file: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    # Preserve the original chapter-level metadata as JSON.
    source_metadata: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
    )
