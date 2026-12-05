
"""
This file defines the RubricRemedy database model.

It connects Kent rubrics with their remedies and stores
the original remedy grade and grade basis.
"""

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    SmallInteger,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class RubricRemedy(Base):
    # Name of the PostgreSQL table.
    __tablename__ = "rubric_remedies"

    # Connect this record to a rubric.
    # Part of the composite primary key.
    rubric_id: Mapped[str] = mapped_column(
        ForeignKey("rubrics.id"),
        primary_key=True,
    )

    # Connect this record to a remedy.
    # Together with rubric_id, this forms the primary key.
    remedy_id: Mapped[int] = mapped_column(
        ForeignKey("remedies.id"),
        primary_key=True,
        index=True,
    )

    # Original remedy grade: 1, 2, or 3.
    grade: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )

    # Original formatting basis: plain, italic, or bold.
    grade_basis: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # Ask PostgreSQL to reject invalid grades and grade bases.
    __table_args__ = (
        CheckConstraint(
            "grade IN (1, 2, 3)",
            name="ck_rubric_remedies_grade",
        ),
        CheckConstraint(
            "grade_basis IN ('plain', 'italic', 'bold')",
            name="ck_rubric_remedies_grade_basis",
        ),
    )
