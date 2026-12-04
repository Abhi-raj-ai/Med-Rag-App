
"""
This file reads all Kent Repertory chapter JSON files,
preserves their original information, generates unique
IDs for rubrics, and saves the normalized data as JSONL.
"""

import json
import hashlib

from pathlib import Path
from collections import defaultdict


# ==================================================
# 1. PROJECT PATHS
# ==================================================

# Find the backend folder automatically.
BASE_DIR = Path(__file__).resolve().parent.parent

# Folder containing the original Kent chapter JSON files.
RAW_DATA_DIR = BASE_DIR / "data" / "raw" / "kent"

# Folder where normalized data will be saved.
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "kent"

# Create the output folder if it does not exist.
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Define the output file paths.
OUTPUT_FILE = OUTPUT_DIR / "rubrics.jsonl"
SUMMARY_FILE = OUTPUT_DIR / "normalization_summary.json"


# ==================================================
# 2. INITIALIZE COUNTERS
# ==================================================

# These variables help us track the normalization process.
total_files = 0
total_rubrics = 0
total_remedy_entries = 0

# Count how many records belong to each chapter.
chapter_counts = defaultdict(int)

# Track generated IDs to detect accidental collisions.
generated_ids = set()


# ==================================================
# 3. GENERATE DETERMINISTIC RUBRIC ID
# ==================================================

def generate_rubric_id(
    source_file,
    chapter_name,
    rubric_path,
    page_no,
    occurrence,
):
    """
    Generate a stable ID using the original source details.

    The same source record will receive the same ID
    when the input files and record ordering remain unchanged.
    """

    # Convert the rubric path list into readable text.
    path_text = " > ".join(rubric_path)

    # Combine all identifying details into one string.
    unique_text = (
        f"{source_file}|"
        f"{chapter_name}|"
        f"{path_text}|"
        f"{page_no}|"
        f"{occurrence}"
    )

    # Convert the combined string into a SHA-256 hash.
    rubric_id = hashlib.sha256(
        unique_text.encode("utf-8")
    ).hexdigest()

    return rubric_id


# ==================================================
# 4. FIND SOURCE JSON FILES
# ==================================================

# Find all JSON files directly inside the Kent data folder.
json_files = sorted(RAW_DATA_DIR.glob("*.json"))

print("=" * 60)
print("KENT REPERTORY DATA NORMALIZATION")
print("=" * 60)

print(f"Source files found: {len(json_files)}")


# ==================================================
# 5. PROCESS EACH CHAPTER FILE
# ==================================================

# Open the output file in write mode.
# Each rubric will be written as one JSON line.
with OUTPUT_FILE.open("w", encoding="utf-8") as output_file:

    for file_path in json_files:

        print(f"\nProcessing: {file_path.name}")

        # Read the original chapter JSON file.
        with file_path.open("r", encoding="utf-8") as file:
            chapter_data = json.load(file)

        # Get the chapter name from the source metadata.
        chapter_name = chapter_data["chapter_name"]

        # Get all rubric records from the chapter.
        rubrics = chapter_data["rubrics"]

        # Keep track of repeated identity components
        # within this source file.
        occurrence_counts = defaultdict(int)

        total_files += 1

        # Process every rubric separately.
        for rubric in rubrics:

            # Get the original rubric path.
            rubric_path = rubric["rubric_path"]

            # Get the original page number.
            page_no = rubric.get("page_no")

            # Create a key for identifying repeated records.
            occurrence_key = (
                chapter_name,
                tuple(rubric_path),
                page_no,
            )

            # Increase the occurrence number for this key.
            occurrence_counts[occurrence_key] += 1

            occurrence = occurrence_counts[occurrence_key]

            # Generate a deterministic ID for this rubric.
            rubric_id = generate_rubric_id(
                source_file=file_path.name,
                chapter_name=chapter_name,
                rubric_path=rubric_path,
                page_no=page_no,
                occurrence=occurrence,
            )

            # Check whether an ID has already been generated.
            if rubric_id in generated_ids:
                raise ValueError(
                    f"Duplicate rubric ID detected: {rubric_id}"
                )

            generated_ids.add(rubric_id)

            # Copy the original rubric data.
            # This keeps original names, grades and metadata.
            normalized_rubric = dict(rubric)

            # Add the generated ID and source information.
            normalized_rubric["rubric_id"] = rubric_id
            normalized_rubric["source_file"] = file_path.name
            normalized_rubric["occurrence"] = occurrence

            # Count the remedies attached to this rubric.
            remedies = rubric.get("remedies", [])

            total_remedy_entries += len(remedies)

            # Update the chapter rubric count.
            chapter_counts[chapter_name] += 1

            total_rubrics += 1

            # Convert the rubric into a JSON string.
            json_line = json.dumps(
                normalized_rubric,
                ensure_ascii=False,
            )

            # Write one rubric as one line in the JSONL file.
            output_file.write(json_line + "\n")

        print(f"Rubrics processed: {len(rubrics)}")


# ==================================================
# 6. CREATE NORMALIZATION SUMMARY
# ==================================================

# Store the final statistics in a dictionary.
summary = {
    "total_files": total_files,
    "total_rubrics": total_rubrics,
    "total_remedy_entries": total_remedy_entries,
    "unique_rubric_ids": len(generated_ids),
    "chapters": dict(chapter_counts),
    "output_file": str(OUTPUT_FILE),
}


# ==================================================
# 7. SAVE NORMALIZATION SUMMARY
# ==================================================

# Save the summary as a JSON file.
with SUMMARY_FILE.open("w", encoding="utf-8") as file:

    json.dump(
        summary,
        file,
        indent=4,
        ensure_ascii=False,
    )


# ==================================================
# 8. DISPLAY FINAL RESULTS
# ==================================================

print("\n" + "=" * 60)
print("NORMALIZATION COMPLETED")
print("=" * 60)

print(f"Total files processed: {total_files}")
print(f"Total rubrics processed: {total_rubrics}")
print(f"Total remedy entries: {total_remedy_entries}")
print(f"Unique rubric IDs: {len(generated_ids)}")

print(f"\nNormalized data: {OUTPUT_FILE}")
print(f"Summary report: {SUMMARY_FILE}")
