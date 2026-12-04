
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    field_validator,
    model_validator,
)


# ==================================================
# 1. BASE CONFIGURATION
# ==================================================

class KentBaseModel(BaseModel):
    model_config = ConfigDict(
        extra="allow",
        str_strip_whitespace=True,
    )


# ==================================================
# 2. PAGE RANGE
# ==================================================

class PageRange(KentBaseModel):
    start: StrictInt = Field(ge=1)
    end: StrictInt = Field(ge=1)

    @model_validator(mode="after")
    def validate_page_range(self):
        if self.start > self.end:
            raise ValueError("Page range start cannot exceed end")

        return self


# ==================================================
# 3. REMEDY SCHEMA
# ==================================================

class RemedyEntry(KentBaseModel):
    name: str = Field(min_length=1)
    grade: StrictInt = Field(ge=1, le=3)

    grade_basis: Literal["plain", "italic", "bold"]

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if not value.strip():
            raise ValueError("Remedy name cannot be empty")

        return value

    @model_validator(mode="after")
    def validate_grade_consistency(self):

        expected_grades = {
            "plain": 1,
            "italic": 2,
            "bold": 3,
        }

        expected_grade = expected_grades[self.grade_basis]

        if self.grade != expected_grade:
            raise ValueError(
                f"Grade {self.grade} does not match "
                f"grade_basis '{self.grade_basis}'. "
                f"Expected grade {expected_grade}."
            )

        return self


# ==================================================
# 4. RUBRIC SCHEMA
# ==================================================

class RubricRecord(KentBaseModel):
    book_name: str | None = None
    author: str | None = None
    chapter_name: str | None = None

    page_no: StrictInt | None = Field(default=None, ge=1)

    rubric_name: str = Field(min_length=1)
    parent_rubric: str | None = None

    rubric_path: list[str] = Field(min_length=1)
    rubric_level: StrictInt = Field(ge=0)

    source_text: str | None = None

    cross_references: list[str] = Field(default_factory=list)

    remedies: list[RemedyEntry] = Field(default_factory=list)

    source_url: str | None = None

    @field_validator("rubric_name")
    @classmethod
    def validate_rubric_name(cls, value):
        if not value.strip():
            raise ValueError("Rubric name cannot be empty")

        return value

    @field_validator("rubric_path")
    @classmethod
    def validate_rubric_path(cls, value):

        if not value:
            raise ValueError("Rubric path cannot be empty")

        if any(not part.strip() for part in value):
            raise ValueError("Rubric path contains an empty element")

        return value


# ==================================================
# 5. COMPLETE KENT CHAPTER SCHEMA
# ==================================================

class KentChapter(KentBaseModel):
    book_name: str = Field(min_length=1)
    author: str = Field(min_length=1)
    chapter_name: str = Field(min_length=1)

    page_range: PageRange

    grading_rule: str = Field(min_length=1)

    rubrics: list[RubricRecord]

