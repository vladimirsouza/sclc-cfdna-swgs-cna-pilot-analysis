#!/usr/bin/env python3
"""Compare ichorCNA segment calls and local logR across shared intervals."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from bisect import bisect_left, bisect_right
from itertools import pairwise
from operator import itemgetter
from pathlib import Path
from statistics import median
from typing import Any

if __package__:
    from .ichorcna_inputs import read_sample_tables
    from .validate_longitudinal_inputs import validate_inputs
else:
    from ichorcna_inputs import read_sample_tables
    from validate_longitudinal_inputs import validate_inputs

# Keep source segment attributes separate from statistics computed on smaller intervals.
SAMPLE_FIELDS = (
    ("start", "segment_start"),
    ("end", "segment_end"),
    ("copy.number", "copy_number"),
    ("call", "call"),
    ("Corrected_Copy_Number", "corrected_copy_number"),
    ("Corrected_Call", "corrected_call"),
    ("num.mark", "segment_num_mark"),
)


def sample_segment_for_interval(
    segments: list[dict[str, Any]], starts: list[int], interval_start: int, interval_end: int
) -> dict[str, Any] | None:
    """Return the source segment covering the whole interval, if one exists."""
    # For non-overlapping segments, only the last start at or before the interval can cover it.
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
    bins_by_sample: dict[str, dict[str, list[tuple[int, float]]]],
    bin_size_bp: int,
    output: Path,
) -> int:
    """Split all samples' segments at their combined boundaries for one patient.

    For 1-based closed intervals, each segment contributes its start and
    end + 1 as split points. Adjacent split points define non-overlapping
    shared intervals that can be compared across the selected time points.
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
        fieldnames.extend([
            f"{sample_id}.interval_usable_bins",
            f"{sample_id}.interval_median_logR",
        ])

    written = 0
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        writer.writeheader()

        for chrom in chroms:
            # Use the union of boundaries from all selected time points. This keeps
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
                    usable_bins = bins_by_sample[sample_id].get(chrom, [])
                    # The right boundary belongs to the next interval. Only finite logR values are indexed.
                    first_bin = bisect_left(usable_bins, left, key=itemgetter(0))
                    after_last_bin = bisect_left(usable_bins, right, lo=first_bin, key=itemgetter(0))
                    values = [log_r for _, log_r in usable_bins[first_bin:after_last_bin]]
                    record[f"{sample_id}.interval_usable_bins"] = after_last_bin - first_bin
                    record[f"{sample_id}.interval_median_logR"] = median(values) if values else "NA"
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--sample-sheet", type=Path, help="Optional longitudinal TSV in time-point order")
    parser.add_argument("--bin-size-bp", type=int, help="Expected bin width in bp (inferred if omitted)")
    parser.add_argument(
        "--validated-report", type=Path,
        help="Read selection and bin width from Nextflow's input validation report",
    )
    args = parser.parse_args()
    if args.validated_report and (args.sample_sheet or args.bin_size_bp is not None):
        parser.error("--validated-report supplies the sample selection and bin width")

    try:
        if args.validated_report:
            # Nextflow supplies the patient report after the cohort bin-width check succeeds.
            report = json.loads(args.validated_report.read_text(encoding="utf-8"))
            if not isinstance(report, dict) or report.get("status") != "passed":
                raise ValueError(f"{args.validated_report}: expected a successful validation report")
            width = report.get("bin_size_bp")
            if not isinstance(width, int) or width <= 0 or not report.get("samples"):
                raise ValueError(f"{args.validated_report}: missing a verified bin width or sample list")
            tables = {}
        else:
            report, tables = validate_inputs(args.input_dir, args.sample_sheet, args.bin_size_bp, keep_tables=True)

        bin_size_bp = report["bin_size_bp"]
        samples_by_patient = {}
        for sample in report["samples"]:
            samples_by_patient.setdefault(sample["patient_id"], []).append(sample["sample_id"])

        args.output_dir.mkdir(parents=True, exist_ok=True)
        total = 0
        for patient, sample_ids in samples_by_patient.items():
            segments_by_sample = {}
            bins_by_sample = {}
            for sample_id in sample_ids:
                if args.validated_report:
                    _, segments, _, bins = read_sample_tables(args.input_dir, sample_id)
                else:
                    segments, bins = tables.pop(sample_id)
                segments_by_sample[sample_id] = [segment for _, segment in segments]
                bins_by_chrom = {}
                for _, bin_record in bins:
                    if bin_record.log_r is not None:
                        bins_by_chrom.setdefault(bin_record.chrom, []).append((bin_record.start, bin_record.log_r))
                for usable_bins in bins_by_chrom.values():
                    usable_bins.sort()
                bins_by_sample[sample_id] = bins_by_chrom

            output = args.output_dir / f"{patient}.harmonized_intervals.tsv"
            total += write_patient_intervals(patient, sample_ids, segments_by_sample, bins_by_sample, bin_size_bp, output)
            print(f"Wrote {output}")

        print(f"Created harmonized intervals for {len(report['samples'])} samples ({total} intervals).")
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
