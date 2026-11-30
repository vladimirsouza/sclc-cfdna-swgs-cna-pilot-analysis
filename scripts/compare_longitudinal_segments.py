#!/usr/bin/env python3
"""Create shared genomic intervals for a four-timepoint segment comparison.

This is a standalone analysis script. A later Nextflow workflow can call it
after staging the per-sample ichorCNA ``.seg.txt`` files.

The script uses the corrected segment state (Corrected_Copy_Number and
Corrected_Call), while retaining the original copy.number and call columns.
Intervals without a segment record in a sample are reported explicitly as
NO_SEGMENT_RECORD; they are never converted to NEUT.
"""

from __future__ import annotations

import argparse
import csv
import sys
from bisect import bisect_right
from pathlib import Path
from typing import Any

# The pilot contains these eight samples. Keep their order chronological so
# the output columns are easy to read from T0 through T3.
# The CATS-023 IDs use lowercase "t" in the files, so preserve their exact IDs.
SAMPLES_BY_PATIENT = {
    "CATS-008": ["CATS-008_T0", "CATS-008_T1", "CATS-008_T2", "CATS-008_T3"],
    "CATS-023": ["CATS-023_t0", "CATS-023_t1", "CATS-023_t2", "CATS-023_t3"],
}

# These columns are required to compare corrected segment states and retain
# the original state and signal for review.
REQUIRED_COLUMNS = {
    "ID",
    "chrom",
    "start",
    "end",
    "num.mark",
    "seg.median.logR",
    "copy.number",
    "call",
    "Corrected_Copy_Number",
    "Corrected_Call",
}

# Map each input column to a clear sample-specific output column name.
# Both original and corrected calls/states are kept for side-by-side review.
SAMPLE_FIELDS = (
    ("copy.number", "copy_number"),
    ("call", "call"),
    ("Corrected_Copy_Number", "corrected_copy_number"),
    ("Corrected_Call", "corrected_call"),
    ("seg.median.logR", "segment_median_logR"),
    ("num.mark", "num_mark"),
)


def fail(message: str) -> None:
    raise ValueError(message)


def parse_int(value: str, label: str, path: Path, line_number: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{path}:{line_number}: {label} must be an integer: {value!r}") from exc


def read_segments(path: Path, expected_sample: str) -> list[dict[str, Any]]:
    """Read one sample's segment table and check its basic structure."""
    if not path.is_file():
        fail(f"Missing segment file: {path}")

    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        columns = set(reader.fieldnames or [])
        missing = sorted(REQUIRED_COLUMNS - columns)
        if missing:
            fail(f"{path}: missing required columns: {', '.join(missing)}")

        segments = []
        for line_number, row in enumerate(reader, start=2):
            # The sample ID inside the file must agree with the file expected
            # from its name. This prevents accidentally mixing samples.
            sample_id = row["ID"].strip()
            if sample_id != expected_sample:
                fail(
                    f"{path}:{line_number}: ID {sample_id!r} does not match "
                    f"expected sample {expected_sample!r}"
                )

            chrom = row["chrom"].strip()
            if not chrom:
                fail(f"{path}:{line_number}: chromosome is empty")

            # ichorCNA coordinates here are treated as 1-based, closed
            # intervals: both start and end bases are included.
            start = parse_int(row["start"], "start", path, line_number)
            end = parse_int(row["end"], "end", path, line_number)
            if start < 1 or end < start:
                fail(f"{path}:{line_number}: invalid 1-based closed interval {start}-{end}")

            # The corrected state is the primary state for this comparison,
            # as specified in project_description_v6.1. Original fields are
            # retained below so any correction can be reviewed.
            corrected_copy_number = parse_int(
                row["Corrected_Copy_Number"], "Corrected_Copy_Number", path, line_number
            )
            if not row["Corrected_Call"].strip():
                fail(f"{path}:{line_number}: Corrected_Call is empty")

            segments.append(
                {
                    "chrom": chrom,
                    "start": start,
                    "end": end,
                    "copy.number": row["copy.number"].strip(),
                    "call": row["call"].strip(),
                    "Corrected_Copy_Number": corrected_copy_number,
                    "Corrected_Call": row["Corrected_Call"].strip(),
                    "seg.median.logR": row["seg.median.logR"].strip(),
                    "num.mark": row["num.mark"].strip(),
                }
            )

    if not segments:
        fail(f"{path}: no segment records")

    # Sort by genomic coordinates, never by the original row number.
    segments.sort(key=lambda segment: (segment["chrom"], segment["start"], segment["end"]))
    previous_by_chrom: dict[str, dict[str, Any]] = {}
    for segment in segments:
        previous = previous_by_chrom.get(segment["chrom"])
        # Overlaps would make it ambiguous which state belongs to a shared
        # interval, so stop rather than choose one silently. Gaps are allowed.
        if previous and segment["start"] <= previous["end"]:
            fail(
                f"{path}: overlapping segments on {segment['chrom']}: "
                f"{previous['start']}-{previous['end']} and "
                f"{segment['start']}-{segment['end']}"
            )
        previous_by_chrom[segment["chrom"]] = segment

    return segments


def sample_segment_for_interval(
    segments: list[dict[str, Any]], starts: list[int], interval_start: int, interval_end: int
) -> dict[str, Any] | None:
    """Return the source segment covering the whole interval, if one exists."""
    index = bisect_right(starts, interval_start) - 1
    if index < 0:
        return None
    segment = segments[index]
    if segment["start"] <= interval_start and segment["end"] >= interval_end:
        return segment
    return None


def write_patient_intervals(
    patient: str, sample_ids: list[str], segments_by_sample: dict[str, list[dict[str, Any]]], output: Path
) -> int:
    """Split all samples' segments at their combined boundaries for one patient.

    For 1-based closed intervals, each segment contributes its start and
    end + 1 as split points. Adjacent split points define non-overlapping
    shared intervals that can be compared across all four timepoints.
    """
    chroms = sorted(
        {segment["chrom"] for sample in sample_ids for segment in segments_by_sample[sample]},
        key=lambda chrom: (int(chrom[3:]) if chrom.startswith("chr") and chrom[3:].isdigit() else 10_000, chrom),
    )
    starts_by_sample_chrom: dict[tuple[str, str], list[int]] = {}
    segments_by_sample_chrom: dict[tuple[str, str], list[dict[str, Any]]] = {}

    # Build per-sample, per-chromosome indexes so each shared interval can be
    # matched to the segment that covers it.
    for sample_id in sample_ids:
        grouped: dict[str, list[dict[str, Any]]] = {}
        for segment in segments_by_sample[sample_id]:
            grouped.setdefault(segment["chrom"], []).append(segment)
        for chrom, segments in grouped.items():
            segments.sort(key=lambda segment: segment["start"])
            segments_by_sample_chrom[(sample_id, chrom)] = segments
            starts_by_sample_chrom[(sample_id, chrom)] = [segment["start"] for segment in segments]

    fieldnames = ["patient", "chrom", "interval_start", "interval_end", "interval_length_bp"]
    for sample_id in sample_ids:
        fieldnames.append(f"{sample_id}.segment_status")
        fieldnames.extend(f"{sample_id}.{out_name}" for _, out_name in SAMPLE_FIELDS)

    written = 0
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        writer.writeheader()

        for chrom in chroms:
            # Use the union of boundaries from T0, T1, T2, and T3. This keeps
            # short edge intervals when segment boundaries differ.
            boundaries = set()
            for sample_id in sample_ids:
                for segment in segments_by_sample_chrom.get((sample_id, chrom), []):
                    boundaries.add(segment["start"])
                    boundaries.add(segment["end"] + 1)
            ordered_boundaries = sorted(boundaries)

            for left, right in zip(ordered_boundaries, ordered_boundaries[1:]):
                interval_start, interval_end = left, right - 1
                if interval_end < interval_start:
                    continue

                record: dict[str, Any] = {
                    "patient": patient,
                    "chrom": chrom,
                    "interval_start": interval_start,
                    "interval_end": interval_end,
                    "interval_length_bp": interval_end - interval_start + 1,
                }
                for sample_id in sample_ids:
                    segments = segments_by_sample_chrom.get((sample_id, chrom), [])
                    starts = starts_by_sample_chrom.get((sample_id, chrom), [])
                    segment = sample_segment_for_interval(segments, starts, interval_start, interval_end)
                    # A gap in a sample's segment file is not evidence of a
                    # neutral state. Preserve it as no segment record.
                    record[f"{sample_id}.segment_status"] = (
                        "SEGMENT_RECORDED" if segment else "NO_SEGMENT_RECORD"
                    )
                    for source_name, output_name in SAMPLE_FIELDS:
                        record[f"{sample_id}.{output_name}"] = segment[source_name] if segment else "NA"

                writer.writerow(record)
                written += 1

    return written


def main() -> int:
    """Load the fixed pilot inputs and write one harmonized table per patient."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-dir",
        type=Path,
        required=True,
        help="Directory containing the eight per-sample ichorCNA .seg.txt files",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="Directory for the two patient-level harmonized interval TSV files",
    )
    args = parser.parse_args()

    try:
        segments_by_sample = {}
        # Read all eight files before writing outputs, so a missing or
        # malformed input cannot leave only part of the pilot output behind.
        for sample_ids in SAMPLES_BY_PATIENT.values():
            for sample_id in sample_ids:
                path = args.input_dir / f"{sample_id}.seg.txt"
                segments_by_sample[sample_id] = read_segments(path, sample_id)

        args.output_dir.mkdir(parents=True, exist_ok=True)
        total = 0
        # Each patient's longitudinal comparison is kept in its own TSV.
        for patient, sample_ids in SAMPLES_BY_PATIENT.items():
            output = args.output_dir / f"{patient}.harmonized_intervals.tsv"
            total += write_patient_intervals(patient, sample_ids, segments_by_sample, output)
            print(f"Wrote {output}")

        print(f"Created harmonized intervals for {len(segments_by_sample)} samples ({total} intervals).")
        return 0
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
