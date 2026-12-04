
import json
import csv

from pathlib import Path
from collections import Counter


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

total_chapters = 0
total_rubrics = 0
total_remedy_entries = 0

rubric_levels = Counter()
remedy_names = Counter()
remedy_grades = Counter()
duplicate_paths = Counter()

missing_fields = Counter()

invalid_grades = []
invalid_files = []


# ==================================================
# 3. EXPECTED FIELDS
# ==================================================

REQUIRED_RUBRIC_FIELDS = [
    "rubric_name",
    "rubric_path",
    "rubric_level",
    "remedies",
]


# ==================================================
# 4. FIND JSON FILES
# ==================================================

json_files = sorted(KENT_DATA_DIR.glob("*.json"))

print("=" * 50)
print("KENT REPERTORY DATA PROFILER")
print("=" * 50)

print(f"Data directory: {KENT_DATA_DIR}")
print(f"JSON files found: {len(json_files)}")


# ==================================================
# 5. PROCESS EACH CHAPTER
# ==================================================

chapter_reports = []

for file_path in json_files:

    print(f"\nProcessing: {file_path.name}")

    try:

        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

    except (json.JSONDecodeError, OSError) as error:

        invalid_files.append({
            "file": file_path.name,
            "error": str(error),
        })

        print(f"ERROR: {error}")
        continue

    if not isinstance(data, dict):

        invalid_files.append({
            "file": file_path.name,
            "error": "JSON root must be an object",
        })

        continue

    rubrics = data.get("rubrics")

    if not isinstance(rubrics, list):

        invalid_files.append({
            "file": file_path.name,
            "error": "Missing or invalid rubrics array",
        })

        continue

    total_chapters += 1

    chapter_name = data.get("chapter_name", file_path.stem)

    chapter_rubric_count = 0
    chapter_remedy_count = 0

    # ----------------------------------------------
    # PROCESS RUBRICS
    # ----------------------------------------------

    for rubric in rubrics:

        if not isinstance(rubric, dict):

            missing_fields["invalid_rubric_record"] += 1
            continue

        total_rubrics += 1
        chapter_rubric_count += 1

        # Check required fields
        for field in REQUIRED_RUBRIC_FIELDS:

            if field not in rubric or rubric[field] is None:
                missing_fields[field] += 1

        # Count rubric levels
        level = rubric.get("rubric_level")

        if isinstance(level, int) and not isinstance(level, bool):
            rubric_levels[level] += 1

        else:
            missing_fields["invalid_rubric_level"] += 1

        # Detect duplicate rubric paths
        path = rubric.get("rubric_path")

        if isinstance(path, list) and path:

            path_key = tuple(path)
            duplicate_paths[path_key] += 1

        else:
            missing_fields["invalid_rubric_path"] += 1

        # ------------------------------------------
        # PROCESS REMEDIES
        # ------------------------------------------

        remedies = rubric.get("remedies", [])

        if not isinstance(remedies, list):

            missing_fields["invalid_remedies_array"] += 1
            continue

        for remedy in remedies:

            if not isinstance(remedy, dict):

                missing_fields["invalid_remedy_record"] += 1
                continue

            total_remedy_entries += 1
            chapter_remedy_count += 1

            name = remedy.get("name")
            grade = remedy.get("grade")
            grade_basis = remedy.get("grade_basis")

            # Count remedy names
            if isinstance(name, str) and name.strip():

                remedy_names[name.strip()] += 1

            else:
                missing_fields["missing_remedy_name"] += 1

            # Validate grade
            if (
                isinstance(grade, int)
                and not isinstance(grade, bool)
                and grade in (1, 2, 3)
            ):

                remedy_grades[grade] += 1

            else:

                invalid_grades.append({
                    "file": file_path.name,
                    "chapter": chapter_name,
                    "rubric": rubric.get("rubric_name"),
                    "remedy": name,
                    "grade": grade,
                })

            # Validate grade basis
            if grade_basis not in ("plain", "italic", "bold"):

                missing_fields["invalid_grade_basis"] += 1

    # ----------------------------------------------
    # CHAPTER SUMMARY
    # ----------------------------------------------

    chapter_reports.append({
        "file": file_path.name,
        "chapter": chapter_name,
        "rubrics": chapter_rubric_count,
        "remedy_entries": chapter_remedy_count,
    })


# ==================================================
# 6. CALCULATE DUPLICATES
# ==================================================

duplicate_path_details = {
    " > ".join(path): count
    for path, count in duplicate_paths.items()
    if count > 1
}


# ==================================================
# 7. DISPLAY SUMMARY
# ==================================================

print("\n" + "=" * 50)
print("DATASET SUMMARY")
print("=" * 50)

print(f"Total chapters loaded: {total_chapters}")
print(f"Total rubric records: {total_rubrics}")
print(f"Total remedy entries: {total_remedy_entries}")
print(f"Unique remedy names: {len(remedy_names)}")
print(f"Duplicate rubric paths: {len(duplicate_path_details)}")

print("\nRUBRIC LEVEL DISTRIBUTION")

for level, count in sorted(rubric_levels.items()):

    print(f"Level {level}: {count}")

print("\nREMEDY GRADE DISTRIBUTION")

for grade, count in sorted(remedy_grades.items()):

    print(f"Grade {grade}: {count}")

print("\nMISSING OR INVALID FIELDS")

if missing_fields:

    for field, count in missing_fields.items():

        print(f"{field}: {count}")

else:

    print("No missing or invalid fields detected.")

print(f"\nInvalid grades: {len(invalid_grades)}")
print(f"Invalid files: {len(invalid_files)}")


# ==================================================
# 8. EXPORT CHAPTER PROFILE CSV
# ==================================================

chapter_csv_path = REPORT_DIR / "chapter_profile.csv"

with chapter_csv_path.open(
    "w",
    newline="",
    encoding="utf-8",
) as file:

    fieldnames = [
        "file",
        "chapter",
        "rubrics",
        "remedy_entries",
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(chapter_reports)


# ==================================================
# 9. EXPORT VALIDATION REPORTS
# ==================================================

reports = {
    "invalid_grades.json": invalid_grades,
    "invalid_files.json": invalid_files,
    "duplicate_paths.json": duplicate_path_details,
    "missing_fields.json": dict(missing_fields),
    "remedy_frequency.json": dict(remedy_names),
}

for filename, report_data in reports.items():

    report_path = REPORT_DIR / filename

    with report_path.open("w", encoding="utf-8") as file:

        json.dump(
            report_data,
            file,
            indent=4,
            ensure_ascii=False,
        )


# ==================================================
# 10. FINISH
# ==================================================

print("\n" + "=" * 50)
print("REPORTS GENERATED SUCCESSFULLY")
print("=" * 50)

print(f"Report location: {REPORT_DIR}")
