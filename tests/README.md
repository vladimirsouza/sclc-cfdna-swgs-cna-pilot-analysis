# Synthetic longitudinal ichorCNA examples

[The sample sheet](data/longitudinal_samples.tsv) lists six fictional samples in
time-point order. Each sample has two tab-separated files under `data/ichorcna/`.
The `.seg.txt` file describes source segments and the `.cna.seg` file gives
bin-level logR. Both include only the columns used by the comparison workflow.
All six samples are valid inputs.

## How to check the expected tables

The expected intervals, source segment assignments, usable counts and medians
were specified by hand before running the comparison. Keep these references
independent of the program under test.

Coordinates are 1-based and inclusive. Each bin spans 500,000 bp. Bin numbers
restart at 1 on each chromosome. For bins a through b, the interval starts at
(a − 1) × 500,000 + 1 and ends at b × 500,000. Its length is
(b − a + 1) × 500,000 bp and its `interval_num_mark` is b − a + 1.

For each patient and chromosome, split wherever any time point starts or
finishes a segment. Copy the full covering segment's coordinates, marker count,
original call and corrected call into each resulting row. Count only finite
logR values within the interval. For two values, average them. For one, use
that value. With none, report zero usable bins and an `NA` median.

Each table cell below gives **usable bin count / median logR**.

## TEST001 — four time points and two chromosomes

On chr1, T0 splits after bin 2, T1 after bin 3 and T2 after bin 5.
T3 spans all six bins. Together these give four intervals. All samples
have a single additional bin on chr2, giving [five expected rows](expected/TEST001.harmonized_intervals.tsv).

| Chromosome | Bins | T0 | T1 | T2 | T3 |
|---|---|---|---|---|---|
| chr1 | 1–2 | 2 / 0 | 1 / 0 | 2 / −0.125 | 2 / 0.25 |
| chr1 | 3 | 1 / 0.5 | 1 / 0 | 1 / 0 | 1 / 0.25 |
| chr1 | 4–5 | 2 / 0.5 | 2 / 0.75 | 1 / 0.25 | 0 / NA |
| chr1 | 6 | 1 / 0.5 | 1 / 0.75 | 1 / −0.5 | 1 / 0.25 |
| chr2 | 1 | 1 / −0.5 | 1 / 0 | 1 / 0.5 | 1 / 0 |

For chr1 bins 4–5 (1,500,001–2,500,000 bp), T1 has median
(0.5 + 1) / 2 = 0.75. Its source covers bins 4–6, so the source marker
count stays 3. Preserve both the original GAIN (3 copies) and corrected
AMP (4 copies). At T2, exclude NaN. At T3, both NA and Inf are unusable,
but the segment remains recorded.

## TEST002 — two time points and a gap

T0 has segments only at chr1 bins 1 and 4. T1 spans bins 1–4.
This gives [three expected rows](expected/TEST002.harmonized_intervals.tsv).
TEST001's breakpoints have no effect on this patient.

| Chromosome | Bins | T0 | T1 |
|---|---|---|---|
| chr1 | 1 | 1 / 0 | 1 / −0.25 |
| chr1 | 2–3 | 1 / 0.125 | 2 / −0.25 |
| chr1 | 4 | 1 / 0.5 | 1 / −0.25 |

For bins 2–3 (500,001–1,500,000 bp), T0 has `NO_SEGMENT_RECORD` and
all seven source fields are `NA`. Bin 2 still contributes 0.125 to the
interval median. T1 has median (−0.5 + 0) / 2 = −0.25.
