# Synthetic longitudinal ichorCNA examples

[The sample sheet](data/longitudinal_samples.tsv) lists six fictional samples in
time-point order. Each sample has two tab-separated files under `data/ichorcna/`.
The `.seg.txt` file describes source segments and the `.cna.seg` file gives
bin-level logR. Both include only the columns used by the comparison workflow.
All six samples are valid inputs.

## Reading the sketches

Each row follows one time point along a chromosome. Genomic coordinates
are 1-based and inclusive. Each bin spans 500 kb. The numbers in the
segment and interval sketches are **corrected copy numbers**. Split all
rows wherever a segment begins or ends at any time point for that patient
and chromosome. Each interval retains its covering segment's coordinates,
marker count (`num.mark`, the segment length divided by the bin size),
original and corrected calls, and copy numbers.

The expected results were calculated by hand before running the comparison.
Interval medians use only finite logR values. Intervals with none report `NA`.

## TEST001 — chr1

T0 splits at 1 Mb, T1 at 1.5 Mb and T2 at 2.5 Mb. T3 has one segment.
These boundaries give four intervals on chr1. Together with chr2, that
gives [five expected rows](expected/TEST001.harmonized_intervals.tsv).

```text
Original segments — corrected copy number
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb     2.5 Mb     3 Mb
          ┌───────────────────┬───────────────────────────────────────┐
T0        │         2         │                   3                   │
          ├───────────────────┴─────────┬─────────────────────────────┤
T1        │              2              │              4              │
          ├─────────────────────────────┴───────────────────┬─────────┤
T2        │                        2                        │    1    │
          ├─────────────────────────────────────────────────┴─────────┤
T3        │                             3                             │
          └───────────────────────────────────────────────────────────┘

Harmonized intervals — corrected copy number
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb     2.5 Mb     3 Mb
          ┌───────────────────┬─────────┬───────────────────┬─────────┐
T0        │         2         │    3    │         3         │    3    │
          ├───────────────────┼─────────┼───────────────────┼─────────┤
T1        │         2         │    2    │         4         │    4    │
          ├───────────────────┼─────────┼───────────────────┼─────────┤
T2        │         2         │    2    │         2         │    1    │
          ├───────────────────┼─────────┼───────────────────┼─────────┤
T3        │         3         │    3    │         3         │    3    │
          └───────────────────┴─────────┴───────────────────┴─────────┘

Original logR per 500 kb bin
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb     2.5 Mb     3 Mb
          ┌─────────┬─────────┬─────────┬─────────┬─────────┬─────────┐
T0        │  -0.125 │  0.125  │   0.5   │   0.25  │   0.75  │   0.5   │
          ├─────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
T1        │    0    │    NA   │    0    │   0.5   │    1    │   0.75  │
          ├─────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
T2        │  -0.25  │    0    │    0    │   0.25  │   NaN   │   -0.5  │
          ├─────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
T3        │  0.125  │  0.375  │   0.25  │    NA   │   Inf   │   0.25  │
          └─────────┴─────────┴─────────┴─────────┴─────────┴─────────┘

Expected median logR per interval
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb     2.5 Mb     3 Mb
          ┌───────────────────┬─────────┬───────────────────┬─────────┐
T0        │        0.0        │   0.5   │        0.5        │   0.5   │
          ├───────────────────┼─────────┼───────────────────┼─────────┤
T1        │        0.0        │   0.0   │        0.75       │   0.75  │
          ├───────────────────┼─────────┼───────────────────┼─────────┤
T2        │       -0.125      │   0.0   │        0.25       │   -0.5  │
          ├───────────────────┼─────────┼───────────────────┼─────────┤
T3        │        0.25       │   0.25  │         NA        │   0.25  │
          └───────────────────┴─────────┴───────────────────┴─────────┘

Expected usable bins per interval
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb     2.5 Mb     3 Mb
          ┌───────────────────┬─────────┬───────────────────┬─────────┐
T0        │         2         │    1    │         2         │    1    │
          ├───────────────────┼─────────┼───────────────────┼─────────┤
T1        │         1         │    1    │         2         │    1    │
          ├───────────────────┼─────────┼───────────────────┼─────────┤
T2        │         2         │    1    │         1         │    1    │
          ├───────────────────┼─────────┼───────────────────┼─────────┤
T3        │         2         │    1    │         0         │    1    │
          └───────────────────┴─────────┴───────────────────┴─────────┘
```

At 1,500,001–2,500,000 bp, the T1 source segment extends to 3 Mb,
so its marker count stays 3 even
though the interval contains two bins. The TSV retains the original
GAIN (3 copies) and corrected AMP (4 copies).

At T2, excluding NaN leaves 0.25. At T3, NA and Inf leave zero usable
bins, but the segment still gives a corrected copy number of 3.

## TEST001 — chr2

Each source segment covers one bin.

```text
Original and harmonized corrected copy number
         1 bp     500 kb
          ┌─────────┐
T0        │    1    │
          ├─────────┤
T1        │    2    │
          ├─────────┤
T2        │    3    │
          ├─────────┤
T3        │    2    │
          └─────────┘

Bin logR and interval median
         1 bp     500 kb
          ┌─────────┐
T0        │   -0.5  │
          ├─────────┤
T1        │    0    │
          ├─────────┤
T2        │   0.5   │
          ├─────────┤
T3        │    0    │
          └─────────┘

Expected usable bins per interval
         1 bp     500 kb
          ┌─────────┐
T0        │    1    │
          ├─────────┤
T1        │    1    │
          ├─────────┤
T2        │    1    │
          ├─────────┤
T3        │    1    │
          └─────────┘
```

## TEST002 — segment gaps on chr1 and chr2

On both chromosomes, T0 lacks a segment from 500,001 to 1,500,000 bp.
T1 spans the full 2 Mb. The T0 bin file contains two rows with `NA` logR
in the chr1 gap and no rows in the chr2 gap.

Only the original bin sketches differ. The other sketches apply to both
chromosomes, with [three expected intervals each](expected/TEST002.harmonized_intervals.tsv).

```text
Original segments — corrected copy number
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb
          ┌─────────┬───────────────────┬─────────┐
T0        │    2    │     No record     │    3    │
          ├─────────┴───────────────────┴─────────┤
T1        │                   1                   │
          └───────────────────────────────────────┘

Harmonized intervals — corrected copy number
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb
          ┌─────────┬───────────────────┬─────────┐
T0        │    2    │         NA        │    3    │
          ├─────────┼───────────────────┼─────────┤
T1        │    1    │         1         │    1    │
          └─────────┴───────────────────┴─────────┘

Original logR per 500 kb bin — chr1
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb
          ┌─────────┬─────────┬─────────┬─────────┐
T0        │    0    │    NA   │    NA   │   0.5   │
          ├─────────┼─────────┼─────────┼─────────┤
T1        │  -0.25  │   -0.5  │    0    │  -0.25  │
          └─────────┴─────────┴─────────┴─────────┘

Original logR per 500 kb bin — chr2
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb
          ┌─────────┬─────────┬─────────┬─────────┐
T0        │    0    │ No row  │ No row  │   0.5   │
          ├─────────┼─────────┼─────────┼─────────┤
T1        │  -0.25  │   -0.5  │    0    │  -0.25  │
          └─────────┴─────────┴─────────┴─────────┘

Expected median logR per interval
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb
          ┌─────────┬───────────────────┬─────────┐
T0        │   0.0   │         NA        │   0.5   │
          ├─────────┼───────────────────┼─────────┤
T1        │  -0.25  │       -0.25       │  -0.25  │
          └─────────┴───────────────────┴─────────┘

Expected usable bins per interval
         1 bp     500 kb     1 Mb     1.5 Mb     2 Mb
          ┌─────────┬───────────────────┬─────────┐
T0        │    1    │         0         │    1    │
          ├─────────┼───────────────────┼─────────┤
T1        │    1    │         2         │    1    │
          └─────────┴───────────────────┴─────────┘
```

Both T0 gaps have `NO_SEGMENT_RECORD`, zero usable bins and an `NA` median.
Each gap spans two bin positions
(`interval_num_mark = 2`), even when neither bin has a row.
