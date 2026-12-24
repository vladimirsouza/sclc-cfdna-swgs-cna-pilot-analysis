#!/usr/bin/env python3
"""Check SAMURAI launch-relative input paths and sample metadata consistency."""

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_FILES = (
    "scripts/run_samurai.sh",
    "config/samurai.config",
    "config/my_laptop.config",
    "metadata/samplesheet.csv",
    "metadata/SraRunTable.csv",
    "data/SRR_Acc_List.txt",
)


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)


def check_fastq(path: Path) -> None:
    if not path.is_file():
        fail(f"Missing or invalid FASTQ file: {path}")

    try:
        # Read one compressed byte to check access and size. This does not validate gzip integrity.
        with path.open("rb") as handle:
            if not handle.read(1):
                fail(f"Empty FASTQ file: {path}")
    except OSError as exc:
        fail(f"Cannot read FASTQ file: {exc}")


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--check-fastq",
    action="store_true",
    help="Require each FASTQ path to point to a readable, nonempty regular file.",
)
args = parser.parse_args()

missing = [path for path in REQUIRED_FILES if not (ROOT / path).is_file()]
if missing:
    fail("Required repository files are missing: " + ", ".join(missing))

samplesheet_path = ROOT / "metadata/samplesheet.csv"
with samplesheet_path.open(newline="", encoding="utf-8") as handle:
    reader = csv.DictReader(handle)
    expected_columns = ["sample", "fastq_1", "status"]
    if reader.fieldnames != expected_columns:
        fail(f"{samplesheet_path.relative_to(ROOT)} must have columns {expected_columns}")
    rows = list(reader)

if not rows:
    fail("metadata/samplesheet.csv has no sample rows")

sample_ids = [row["sample"].strip() for row in rows]
if any(not sample_id for sample_id in sample_ids):
    fail("The samplesheet contains an empty sample ID")
if len(sample_ids) != len(set(sample_ids)):
    fail("The samplesheet contains duplicate sample IDs")

fastq_directory = ROOT / "data" / "fastq"
sample_accessions = []
for line_number, row in enumerate(rows, start=2):
    fastq_value = row["fastq_1"].strip()
    if not fastq_value:
        fail(f"Samplesheet line {line_number} has an empty fastq_1 field")

    fastq_path = Path(fastq_value)
    if fastq_path.is_absolute():
        fail(f"Samplesheet line {line_number} uses an absolute FASTQ path: {fastq_value}")
    if fastq_path.parts[:3] != ("pilot_analysis", "data", "fastq"):
        fail(f"Samplesheet line {line_number} must start with pilot_analysis/data/fastq/: {fastq_value}")

    # The launch path uses pilot_analysis even if the checkout has a different name.
    repository_path = fastq_path.relative_to("pilot_analysis")
    try:
        (ROOT / repository_path).resolve().relative_to(fastq_directory)
    except ValueError:
        fail(f"Samplesheet line {line_number} points outside data/fastq/: {fastq_value}")

    filename = fastq_path.name
    suffix = ".fastq.gz"
    if not filename.endswith(suffix):
        fail(f"Samplesheet line {line_number} must use a .fastq.gz file: {fastq_value}")
    sample_accessions.append(filename[: -len(suffix)])
    if args.check_fastq:
        check_fastq(ROOT / repository_path)

if len(sample_accessions) != len(set(sample_accessions)):
    fail("The samplesheet contains duplicate FASTQ accessions")

accession_file = ROOT / "data/SRR_Acc_List.txt"
with accession_file.open(encoding="utf-8") as handle:
    listed_accessions = [line.strip() for line in handle if line.strip()]
if len(listed_accessions) != len(set(listed_accessions)):
    fail("data/SRR_Acc_List.txt contains duplicate accessions")

run_table_path = ROOT / "metadata/SraRunTable.csv"
with run_table_path.open(newline="", encoding="utf-8") as handle:
    reader = csv.DictReader(handle)
    if not reader.fieldnames or "Run" not in reader.fieldnames:
        fail("metadata/SraRunTable.csv must contain a Run column")
    run_table_accessions = [row["Run"].strip() for row in reader if row.get("Run", "").strip()]

if len(run_table_accessions) != len(set(run_table_accessions)):
    fail("metadata/SraRunTable.csv contains duplicate Run accessions")

# Compare accession membership regardless of row order. This does not verify sample assignments.
sample_accession_set = set(sample_accessions)
if sample_accession_set != set(listed_accessions):
    fail("FASTQ accessions in the samplesheet do not match data/SRR_Acc_List.txt")
if sample_accession_set != set(run_table_accessions):
    fail("FASTQ accessions in the samplesheet do not match metadata/SraRunTable.csv")

print(f"Repository paths and metadata are consistent for {len(rows)} samples.")
if args.check_fastq:
    print("All FASTQ files are readable, nonempty regular files.")
