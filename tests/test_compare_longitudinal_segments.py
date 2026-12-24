"""Test how the comparison script handles gaps between segments in .seg.txt files.

The corresponding regions in .cna.seg files may contain no bins, bins with
missing logR values, or bins with finite logR values. The last scenario
was not observed in the pilot dataset.
"""

import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TESTS = Path(__file__).resolve().parent


@pytest.mark.parametrize("finite_bin", [False, True], ids=["pilot-gaps", "finite-logR-in-gap"])
def test_segment_gaps(tmp_path, finite_bin):
    # Isolate the finite-logR variant so it cannot change the shared synthetic inputs.
    inputs = shutil.copytree(TESTS / "data" / "ichorcna", tmp_path / "ichorcna")
    bins = inputs / "TEST002_T0.cna.seg"
    # Both gaps produce identical summaries, so also check the input distinction.
    with bins.open() as handle:
        gap_rows = [
            (row["chr"], row["start"], row["TEST002_T0.logR"])
            for row in csv.DictReader(handle, delimiter="\t")
            if 500001 <= int(row["start"]) <= 1500000
        ]
    assert gap_rows == [("chr1", "500001", "NA"), ("chr1", "1000001", "NA")]
    if finite_bin:
        bins.write_text(bins.read_text().replace(
            "chr1\t500001\t1000000\tNA", "chr1\t500001\t1000000\t0.125"
        ))

    output = tmp_path / "results"
    subprocess.run([
        sys.executable, str(TESTS.parent / "scripts" / "compare_longitudinal_segments.py"),
        "--input-dir", str(inputs),
        "--sample-sheet", str(TESTS / "data" / "longitudinal_samples.tsv"),
        "--output-dir", str(output),
    ], check=True)

    name = "TEST002.harmonized_intervals.tsv"
    with (TESTS / "expected" / name).open() as handle:
        expected = list(csv.DictReader(handle, delimiter="\t"))
    if finite_bin:
        # Only the usable count and median change. The segment must remain missing.
        gap = next(row for row in expected
                   if row["chrom"] == "chr1" and row["interval_start"] == "500001")
        gap["TEST002_T0.interval_usable_bins"] = "1"
        gap["TEST002_T0.interval_median_logR"] = "0.125"
    with (output / name).open() as handle:
        assert list(csv.DictReader(handle, delimiter="\t")) == expected
