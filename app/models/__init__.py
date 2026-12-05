
"""
This file registers all Med AI database models.

Importing this module loads every model class,
so SQLAlchemy and Alembic can discover their tables.
"""

from app.models.chapter import Chapter
from app.models.rubric import Rubric
from app.models.remedy import Remedy
from app.models.rubric_remedy import RubricRemedy


# Make the models available when app.models is imported.
__all__ = [
    "Chapter",
    "Rubric",
    "Remedy",
    "RubricRemedy",
]
