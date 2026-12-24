"""Validate existing ichorCNA inputs and write a longitudinal comparison report."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__:
    from .ichorcna_inputs import read_sample_sheet, read_sample_tables
else:
    from ichorcna_inputs import read_sample_sheet, read_sample_tables


def validate_samples(sample_sheet: Path | None) -> list[dict[str, str]]:
    samples = []
    seen = set()
    time_points = set()
    counts_by_patient = {}
    for line_number, row in read_sample_sheet(sample_sheet):
        patient, sample, time_point = (row[key] for key in ("patient_id", "sample_id", "time_point"))
        location = f"{sample_sheet}:{line_number}" if sample_sheet else "pilot sample list"
        # IDs become filenames and must each fit in a single path component.
        if any(not name or Path(name).name != name or name in {".", ".."} for name in (patient, sample)):
            raise ValueError(f"{location}: invalid patient or sample ID")
        if not time_point or time_point.casefold() in {"na", "none"}:
            raise ValueError(f"{location}: missing time point for {sample}")
        # Sample IDs are unique across the cohort. Time points may recur across patients.
        if sample in seen or (patient, time_point) in time_points:
            raise ValueError(f"{location}: duplicate sample {sample} or time point {time_point} for {patient}")
        seen.add(sample)
        time_points.add((patient, time_point))
        counts_by_patient[patient] = counts_by_patient.get(patient, 0) + 1
        samples.append(row)
    if not samples:
        raise ValueError(f"{sample_sheet}: no samples")
    for patient, count in counts_by_patient.items():
        if count < 2:
            raise ValueError(f"{sample_sheet}: {patient} needs at least two time points")
    return samples


def validate_inputs(
    input_dir: Path,
    sample_sheet: Path | None,
    expected_bin_size_bp: int | None,
    *,
    keep_tables: bool = False,
):
    """Check all inputs, optionally retaining parsed tables for a standalone run."""
    return validate_sample_tables(
        input_dir, validate_samples(sample_sheet), expected_bin_size_bp, keep_tables=keep_tables,
    )


def validate_sample_tables(
    input_dir: Path,
    samples: list[dict[str, str]],
    expected_bin_size_bp: int | None,
    *,
    keep_tables: bool = False,
):
    """Check the ichorCNA tables for samples that passed sample-sheet validation."""
    bin_size_bp = expected_bin_size_bp
    if bin_size_bp is not None and bin_size_bp <= 0:
        raise ValueError("--bin-size-bp must be positive")
    sample_reports = []
    tables = {}
    for sample in samples:
        sample_id = sample["sample_id"]
        segment_path, segments, bin_path, bins = read_sample_tables(input_dir, sample_id)
        if not bins:
            raise ValueError(f"{bin_path}: no bin records")
        if not segments:
            raise ValueError(f"{segment_path}: no segment records")

        seen_bins = set()
        usable = 0
        for line_number, bin_record in bins:
            chrom, start, end, log_r = bin_record
            if not chrom or start < 1 or end < start:
                raise ValueError(f"{bin_path}:{line_number}: invalid bin coordinates {chrom}:{start}-{end}")
            # Coordinates are 1-based and inclusive. Missing bins are allowed on the shared grid.
            width = end - start + 1
            if bin_size_bp is None:
                bin_size_bp = width
            if width != bin_size_bp or (start - 1) % bin_size_bp:
                raise ValueError(f"{bin_path}:{line_number}: {chrom}:{start}-{end} is off the {bin_size_bp} bp bin grid")
            if (chrom, start) in seen_bins:
                raise ValueError(f"{bin_path}:{line_number}: duplicate bin start on {chrom}: {start}")
            seen_bins.add((chrom, start))
            if log_r is not None:
                usable += 1

        # Sorting makes adjacent comparisons sufficient to detect overlaps within each chromosome.
        segments.sort(key=lambda item: (item[1]["chrom"], item[1]["start"], item[1]["end"]))
        previous_end = {}
        for line_number, segment in segments:
            location = f"{segment_path}:{line_number}"
            chrom, start, end = (segment[key] for key in ("chrom", "start", "end"))
            if segment["ID"] != sample_id:
                raise ValueError(f"{location}: ID {segment['ID']!r} does not match expected sample {sample_id!r}")
            if not segment["Corrected_Call"]:
                raise ValueError(f"{location}: Corrected_Call is empty")
            if not chrom or start < 1 or end < start:
                raise ValueError(f"{location}: invalid segment coordinates {chrom}:{start}-{end}")
            if (start - 1) % bin_size_bp or end % bin_size_bp:
                raise ValueError(f"{location}: {chrom}:{start}-{end} is off the {bin_size_bp} bp bin grid")
            if start <= previous_end.get(chrom, 0):
                raise ValueError(f"{location}: overlapping segments on {chrom} at {start}-{end}")
            previous_end[chrom] = end

        sample_reports.append({
            **sample,
            "segment_file": segment_path.name,
            "bin_file": bin_path.name,
            "segment_count": len(segments),
            "recorded_bins": len(bins),
            "usable_bins": usable,
            "bins_without_finite_logR": len(bins) - usable,
        })
        if keep_tables:
            tables[sample_id] = (segments, bins)

    report = {
        "status": "passed",
        "bin_size_bp": bin_size_bp,
        "bin_size_source": "provided" if expected_bin_size_bp is not None else "inferred",
        "usable_bin_definition": "A recorded bin with finite logR.",
        "checks_passed": [
            "Sample IDs and patient/time-point pairs are unique.",
            "Paired input tables are readable, nonempty, and have the required columns.",
            "Sample IDs match the selected inputs.",
            "Bins and segment boundaries align to a common 1-based grid.",
            "Bins are unique and source segments do not overlap within each sample.",
        ],
        "warnings": [
            f"{sample['sample_id']}: no bins with finite logR"
            for sample in sample_reports if sample["usable_bins"] == 0
        ],
        "samples": sample_reports,
    }
    return report, tables


def merge_validation_reports(paths: list[Path]) -> dict:
    reports = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    # Patient tasks can finish in any order. Keep the cohort report deterministic.
    reports.sort(key=lambda report: report["samples"][0]["patient_id"])
    # Each patient may have inferred a different width from its first bin.
    widths = {report["samples"][0]["patient_id"]: report["bin_size_bp"] for report in reports}
    if len(set(widths.values())) != 1:
        details = ", ".join(f"{patient}={width} bp" for patient, width in widths.items())
        raise ValueError(f"Patients use different bin widths: {details}")
    return {
        **reports[0],
        "samples": [sample for report in reports for sample in report["samples"]],
        "warnings": [warning for report in reports for warning in report["warnings"]],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--input-dir", type=Path)
    mode.add_argument("--list-samples", action="store_true", help="Validate the sheet and print its rows as JSON")
    mode.add_argument("--merge-validation-reports", nargs="+", type=Path, metavar="REPORT")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--sample-sheet", type=Path)
    selection.add_argument("--validated-samples-stdin", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--bin-size-bp", type=int, help="Expected bin width in bp (inferred if omitted)")
    parser.add_argument("--validation-report", type=Path)
    args = parser.parse_args()
    if not args.list_samples and args.validation_report is None:
        parser.error("--validation-report is required when validating or merging tables")

    try:
        if args.list_samples:
            print(json.dumps(validate_samples(args.sample_sheet)))
            return 0
        if args.merge_validation_reports:
            report = merge_validation_reports(args.merge_validation_reports)
        elif args.validated_samples_stdin:
            report, _ = validate_sample_tables(args.input_dir, json.load(sys.stdin), args.bin_size_bp)
        else:
            report, _ = validate_inputs(args.input_dir, args.sample_sheet, args.bin_size_bp)
        args.validation_report.parent.mkdir(parents=True, exist_ok=True)
        args.validation_report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"Validated {len(report['samples'])} samples. Wrote {args.validation_report}")
        return 0
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
