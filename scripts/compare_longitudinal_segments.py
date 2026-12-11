#!/usr/bin/env python3
"""Create shared genomic intervals for a longitudinal segment comparison.

The comparison uses existing per-sample ichorCNA ``.seg.txt`` and ``.cna.seg`` files.

The script uses the corrected segment state (Corrected_Copy_Number and
Corrected_Call), while retaining the original copy.number and call columns.
Intervals without a segment record in a sample are reported explicitly as
NO_SEGMENT_RECORD; they are never converted to NEUT.
interval_num_mark counts bin positions in the shared interval.
Each sample's interval_usable_bins counts bins with finite logR.
Each sample's source_num_mark is copied from its original segment.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from bisect import bisect_left, bisect_right
from itertools import pairwise
from math import isfinite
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
    ("num.mark", "source_num_mark"),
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
            if any(row[column] is None for column in REQUIRED_COLUMNS):
                fail(f"{path}:{line_number}: incomplete segment row")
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


def read_bins(
    path: Path, sample_id: str, bin_size_bp: int | None
) -> tuple[dict[str, list[int]], int, int]:
    """Validate recorded bins and return usable-bin starts, width, and row count."""
    bins_by_chrom = {}
    log_r_column = f"{sample_id}.logR"
    recorded = 0
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if not {"chr", "start", "end", log_r_column}.issubset(reader.fieldnames or []):
            fail(f"{path}: expected chr, start, end, and {log_r_column} bin columns")

        for line_number, row in enumerate(reader, start=2):
            chrom = (row["chr"] or "").strip()
            start = parse_int(row["start"], "start", path, line_number)
            end = parse_int(row["end"], "end", path, line_number)
            if not chrom or start < 1 or end < start:
                fail(f"{path}:{line_number}: invalid bin coordinates {chrom}:{start}-{end}")
            width = end - start + 1
            if bin_size_bp is None:
                bin_size_bp = width
            if width != bin_size_bp or (start - 1) % bin_size_bp:
                fail(f"{path}:{line_number}: {chrom}:{start}-{end} is off the {bin_size_bp} bp bin grid")
            value = row[log_r_column]
            if value is None:
                raise ValueError(f"{path}:{line_number}: missing {log_r_column} field")
            try:
                usable = value.strip() != "NA" and isfinite(float(value))
            except ValueError as exc:
                raise ValueError(f"{path}:{line_number}: invalid logR: {value!r}") from exc
            bins_by_chrom.setdefault(chrom, []).append((start, usable))
            recorded += 1

    if not recorded or bin_size_bp is None:
        raise ValueError(f"{path}: no bin records")

    usable_starts = {}
    for chrom, bins in bins_by_chrom.items():
        bins.sort()
        for previous, current in pairwise(bins):
            if current[0] == previous[0]:
                fail(f"{path}: duplicate bin start on {chrom}: {current[0]}")
        usable_starts[chrom] = [start for start, usable in bins if usable]
    return usable_starts, bin_size_bp, recorded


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
    patient: str,
    sample_ids: list[str],
    segments_by_sample: dict[str, list[dict[str, Any]]],
    usable_by_sample: dict[str, dict[str, list[int]]],
    bin_size_bp: int,
    output: Path,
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

    fieldnames = [
        "patient",
        "chrom",
        "interval_start",
        "interval_end",
        "interval_length_bp",
        "interval_num_mark",
    ]
    for sample_id in sample_ids:
        fieldnames.append(f"{sample_id}.segment_status")
        fieldnames.extend(f"{sample_id}.{out_name}" for _, out_name in SAMPLE_FIELDS)
        fieldnames.append(f"{sample_id}.interval_usable_bins")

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

            for left, right in pairwise(ordered_boundaries):
                interval_start, interval_end = left, right - 1
                interval_length_bp = right - left

                record: dict[str, Any] = {
                    "patient": patient,
                    "chrom": chrom,
                    "interval_start": interval_start,
                    "interval_end": interval_end,
                    "interval_length_bp": interval_length_bp,
                    "interval_num_mark": interval_length_bp // bin_size_bp,
                }
                for sample_id in sample_ids:
                    usable_starts = usable_by_sample[sample_id].get(chrom, [])
                    record[f"{sample_id}.interval_usable_bins"] = (
                        bisect_left(usable_starts, right) - bisect_left(usable_starts, left)
                    )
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


def read_sample_sheet(path: Path) -> dict[str, list[str]]:
    """Read patient and sample IDs in the desired time-point order."""
    samples_by_patient = {}
    seen = set()
    time_points = set()
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if not {"patient_id", "sample_id", "time_point"}.issubset(reader.fieldnames or []):
            fail(f"{path}: expected patient_id, sample_id, and time_point columns")
        for line_number, row in enumerate(reader, start=2):
            patient, sample, time_point = (
                (row[column] or "").strip() for column in ("patient_id", "sample_id", "time_point")
            )
            if any(not name or Path(name).name != name or name in {".", ".."} for name in (patient, sample)):
                fail(f"{path}:{line_number}: invalid patient or sample ID")
            if not time_point or sample in seen or (patient, time_point) in time_points:
                fail(f"{path}:{line_number}: missing time point or duplicate sample or patient/time point")
            seen.add(sample)
            time_points.add((patient, time_point))
            samples_by_patient.setdefault(patient, []).append(sample)
    if not samples_by_patient:
        fail(f"{path}: no samples")
    for patient, samples in samples_by_patient.items():
        if len(samples) < 2:
            fail(f"{path}: {patient} needs at least two time points")
    return samples_by_patient


def main() -> int:
    """Validate inputs or write one harmonized table per patient."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-dir",
        type=Path,
        required=True,
        help="Directory containing the per-sample ichorCNA .seg.txt and .cna.seg files",
    )
    parser.add_argument("--sample-sheet", type=Path, help="Optional longitudinal TSV in time-point order")
    parser.add_argument("--bin-size-bp", type=int, help="Expected bin width in bp (inferred if omitted)")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--output-dir",
        type=Path,
        help="Directory for the patient-level harmonized interval TSV files",
    )
    mode.add_argument("--validation-report", type=Path, help="Validate the inputs and write a JSON report")
    args = parser.parse_args()

    try:
        bin_size_bp = args.bin_size_bp
        if bin_size_bp is not None and bin_size_bp <= 0:
            fail("--bin-size-bp must be positive")
        samples_by_patient = read_sample_sheet(args.sample_sheet) if args.sample_sheet else SAMPLES_BY_PATIENT
        segments_by_sample = {}
        usable_by_sample = {}
        sample_checks = []
        for patient, sample_ids in samples_by_patient.items():
            for sample_id in sample_ids:
                path = args.input_dir / f"{sample_id}.seg.txt"
                segments = read_segments(path, sample_id)
                bin_path = args.input_dir / f"{sample_id}.cna.seg"
                usable_bins, bin_size_bp, recorded = read_bins(bin_path, sample_id, bin_size_bp)
                for segment in segments:
                    if (segment["start"] - 1) % bin_size_bp or segment["end"] % bin_size_bp:
                        fail(
                            f"{path}: {segment['chrom']}:{segment['start']}-{segment['end']} "
                            f"is off the {bin_size_bp} bp bin grid"
                        )
                segments_by_sample[sample_id] = segments
                usable_by_sample[sample_id] = usable_bins
                if args.validation_report:
                    usable_count = sum(map(len, usable_bins.values()))
                    sample_checks.append({
                        "patient_id": patient,
                        "sample_id": sample_id,
                        "segment_file": path.name,
                        "bin_file": bin_path.name,
                        "segment_count": len(segments),
                        "recorded_bins": recorded,
                        "usable_bins": usable_count,
                        "bins_without_finite_logR": recorded - usable_count,
                    })

        if args.validation_report:
            report = {
                "status": "passed",
                "bin_size_bp": bin_size_bp,
                "bin_size_source": "provided" if args.bin_size_bp is not None else "inferred",
                "usable_bin_definition": "A recorded bin with finite logR.",
                "checks_passed": [
                    "Input tables are readable, nonempty, and have the required columns.",
                    "Sample IDs match the selected inputs.",
                    "Coordinates use non-overlapping 1-based intervals on a common bin grid.",
                ],
                "warnings": [
                    f"{sample['sample_id']}: no bins with finite logR"
                    for sample in sample_checks if sample["usable_bins"] == 0
                ],
                "samples": sample_checks,
            }
            args.validation_report.parent.mkdir(parents=True, exist_ok=True)
            args.validation_report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            print(f"Validated {len(sample_checks)} samples. Wrote {args.validation_report}")
            return 0

        assert bin_size_bp is not None
        args.output_dir.mkdir(parents=True, exist_ok=True)
        total = 0
        # Each patient's longitudinal comparison is kept in its own TSV.
        for patient, sample_ids in samples_by_patient.items():
            output = args.output_dir / f"{patient}.harmonized_intervals.tsv"
            total += write_patient_intervals(patient, sample_ids, segments_by_sample, usable_by_sample, bin_size_bp, output)
            print(f"Wrote {output}")

        print(f"Created harmonized intervals for {len(segments_by_sample)} samples ({total} intervals).")
        return 0
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
