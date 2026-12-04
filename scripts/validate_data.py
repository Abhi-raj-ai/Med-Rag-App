
import json

from pathlib import Path
from collections import Counter

from pydantic import ValidationError

from app.schemas.kent import KentChapter


# ==================================================
# 1. PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

KENT_DATA_DIR = BASE_DIR / "data" / "raw" / "kent"
REPORT_DIR = BASE_DIR / "data" / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 2. INITIALIZE COUNTERS
# ==================================================

total_files = 0
valid_files = 0
invalid_files = 0

total_rubrics = 0
valid_rubrics = 0
invalid_rubrics = 0

total_remedies = 0

error_summary = Counter()
validation_errors = []


# ==================================================
# 3. FIND JSON FILES
# ==================================================

json_files = sorted(KENT_DATA_DIR.glob("*.json"))

print("=" * 60)
print("KENT REPERTORY - PYDANTIC VALIDATION")
print("=" * 60)

print(f"JSON files found: {len(json_files)}")


# ==================================================
# 4. VALIDATE EACH CHAPTER
# ==================================================

for file_path in json_files:

    total_files += 1

    print(f"\nValidating: {file_path.name}")

    try:

        with file_path.open("r", encoding="utf-8") as file:
            raw_data = json.load(file)

    except (json.JSONDecodeError, OSError) as error:

        invalid_files += 1

        validation_errors.append({
            "file": file_path.name,
            "error_type": "JSON loading error",
            "error": str(error),
        })

        print("INVALID: Could not read JSON")
        continue

    try:

        chapter = KentChapter.model_validate(raw_data)

        valid_files += 1

        total_rubrics += len(chapter.rubrics)

        valid_rubrics += len(chapter.rubrics)

        chapter_remedies = sum(
            len(rubric.remedies)
            for rubric in chapter.rubrics
        )

        total_remedies += chapter_remedies

        print("VALID")

        print(f"Rubrics: {len(chapter.rubrics)}")
        print(f"Remedy entries: {chapter_remedies}")

    except ValidationError as error:

        invalid_files += 1

        print("INVALID")

        # Validate rubric records separately to identify
        # exactly which rubric records contain errors.

        if isinstance(raw_data, dict):

            raw_rubrics = raw_data.get("rubrics", [])

            if isinstance(raw_rubrics, list):

                for index, raw_rubric in enumerate(raw_rubrics):

                    if not isinstance(raw_rubric, dict):
                        invalid_rubrics += 1
                        total_rubrics += 1

                        validation_errors.append({
                            "file": file_path.name,
                            "rubric_index": index,
                            "error": "Rubric record must be an object",
                        })

                        continue

                    try:

                        # Validate one rubric independently.
                        from app.schemas.kent import RubricRecord

                        RubricRecord.model_validate(raw_rubric)

                        valid_rubrics += 1

                    except ValidationError as rubric_error:

                        invalid_rubrics += 1

                        for issue in rubric_error.errors():

                            error_type = issue["type"]
                            error_summary[error_type] += 1

                            validation_errors.append({
                                "file": file_path.name,
                                "rubric_index": index,
                                "rubric_name": raw_rubric.get(
                                    "rubric_name"
                                ),
                                "field": ".".join(
                                    str(part)
                                    for part in issue["loc"]
                                ),
                                "error_type": error_type,
                                "message": issue["msg"],
                            })

                total_rubrics += len(raw_rubrics)

        # Capture chapter-level validation errors.
        for issue in error.errors():

            if issue["loc"] and issue["loc"][0] != "rubrics":

                error_summary[issue["type"]] += 1

                validation_errors.append({
                    "file": file_path.name,
                    "field": ".".join(
                        str(part)
                        for part in issue["loc"]
                    ),
                    "error_type": issue["type"],
                    "message": issue["msg"],
                })


# ==================================================
# 5. DISPLAY SUMMARY
# ==================================================

print("\n" + "=" * 60)
print("VALIDATION SUMMARY")
print("=" * 60)

print(f"Total files: {total_files}")
print(f"Valid files: {valid_files}")
print(f"Invalid files: {invalid_files}")

print(f"\nTotal rubric records: {total_rubrics}")
print(f"Valid rubric records: {valid_rubrics}")
print(f"Invalid rubric records: {invalid_rubrics}")

print(f"\nRemedy entries in valid chapters: {total_remedies}")

print("\nERROR DISTRIBUTION")

if error_summary:

    for error_type, count in error_summary.items():

        print(f"{error_type}: {count}")

else:

    print("No validation errors detected.")


# ==================================================
# 6. EXPORT VALIDATION REPORT
# ==================================================

report_path = REPORT_DIR / "validation_errors.json"

with report_path.open("w", encoding="utf-8") as file:

    json.dump(
        validation_errors,
        file,
        indent=4,
        ensure_ascii=False,
    )


# ==================================================
# 7. EXPORT SUMMARY REPORT
# ==================================================

summary = {
    "total_files": total_files,
    "valid_files": valid_files,
    "invalid_files": invalid_files,
    "total_rubrics": total_rubrics,
    "valid_rubrics": valid_rubrics,
    "invalid_rubrics": invalid_rubrics,
    "remedy_entries_in_valid_chapters": total_remedies,
    "error_distribution": dict(error_summary),
}

summary_path = REPORT_DIR / "validation_summary.json"

with summary_path.open("w", encoding="utf-8") as file:

    json.dump(
        summary,
        file,
        indent=4,
        ensure_ascii=False,
    )


# ==================================================
# 8. FINISH
# ==================================================

print("\n" + "=" * 60)
print("VALIDATION REPORTS GENERATED")
print("=" * 60)

print(f"Error report: {report_path}")
print(f"Summary report: {summary_path}")
