"""Read the ichorCNA tables used by validation and longitudinal comparison."""

from __future__ import annotations

import csv
from math import isfinite
from pathlib import Path
from typing import NamedTuple

# Read only the ichorCNA fields required for validation and comparison.
SEGMENT_COLUMNS = (
    "ID", "chrom", "start", "end", "num.mark", "seg.median.logR",
    "copy.number", "call", "Corrected_Copy_Number", "Corrected_Call",
)
SAMPLE_COLUMNS = ("patient_id", "sample_id", "time_point")
PILOT_SAMPLES = {
    "CATS-008": ["CATS-008_T0", "CATS-008_T1", "CATS-008_T2", "CATS-008_T3"],
    "CATS-023": ["CATS-023_t0", "CATS-023_t1", "CATS-023_t2", "CATS-023_t3"],
}


class Bin(NamedTuple):
    chrom: str
    start: int
    end: int
    log_r: float | None


def read_rows(path: Path, columns: tuple[str, ...], kind: str):
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        missing = sorted(set(columns) - set(reader.fieldnames or []))
        if missing:
            raise ValueError(f"{path}: missing required columns: {', '.join(missing)}")
        for row in reader:
            if any(row[column] is None for column in columns):
                raise ValueError(f"{path}:{reader.line_num}: incomplete {kind} row")
            # Keep source line numbers for diagnostics even when segments are sorted later.
            yield reader.line_num, {column: row[column].strip() for column in columns}


def parse_int(value: str, label: str, path: Path, line_number: int) -> int:
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{path}:{line_number}: {label} must be an integer: {value!r}") from exc


def read_segments(path: Path):
    for line_number, row in read_rows(path, SEGMENT_COLUMNS, "segment"):
        for column in ("start", "end", "Corrected_Copy_Number"):
            row[column] = parse_int(row[column], column, path, line_number)
        yield line_number, row


def read_bins(path: Path, sample_id: str):
    log_r_column = f"{sample_id}.logR"
    for line_number, row in read_rows(path, ("chr", "start", "end", log_r_column), "bin"):
        start = parse_int(row["start"], "start", path, line_number)
        end = parse_int(row["end"], "end", path, line_number)
        value = row[log_r_column]
        try:
            log_r = None if value == "NA" else float(value)
        except ValueError as exc:
            raise ValueError(f"{path}:{line_number}: invalid logR: {value!r}") from exc
        # Keep the bin for coordinate checks even when its signal cannot contribute to a median.
        if log_r is not None and not isfinite(log_r):
            log_r = None
        yield line_number, Bin(row["chr"], start, end, log_r)


def read_sample_sheet(path: Path | None):
    if path is not None:
        yield from read_rows(path, SAMPLE_COLUMNS, "sample sheet")
        return
    # Preserve the exact sample ID capitalization used in filenames and logR headers.
    for patient, samples in PILOT_SAMPLES.items():
        for index, sample_id in enumerate(samples):
            yield None, {"patient_id": patient, "sample_id": sample_id, "time_point": f"T{index}"}


def read_sample_tables(input_dir: Path, sample_id: str):
    segment_path = input_dir / f"{sample_id}.seg.txt"
    bin_path = input_dir / f"{sample_id}.cna.seg"
    return segment_path, list(read_segments(segment_path)), bin_path, list(read_bins(bin_path, sample_id))
