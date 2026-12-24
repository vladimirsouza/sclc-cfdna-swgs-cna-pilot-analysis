# SCLC cfDNA sWGS CNA Pilot Analysis

This repository documents a technical pilot of longitudinal shallow whole-genome sequencing (sWGS) data from cell-free DNA (cfDNA) in the CATS/ML43257 small-cell lung cancer study (BioProject PRJNA1260986). The pilot uses eight samples from two patients, CATS-008 and CATS-023, with one sample at each of four time points: baseline (T0), after treatment cycles 1 and 2 (T1 and T2), and disease progression (T3).

The samples were processed together with the SAMURAI liquid-biopsy workflow and ichorCNA. The purpose is to check data preparation, workflow execution, quality-control outputs, copy-number analysis, and resource requirements before expanding to a larger cohort. The two-patient pilot is descriptive and is not intended to support cohort-level biological conclusions.

## Samples

| Patient | Time point | Sample ID | SRA run |
|---|---|---|---|
| CATS-008 | T0, baseline | CATS-008_T0 | SRR33483269 |
| CATS-008 | T1, after cycle 1 | CATS-008_T1 | SRR33483268 |
| CATS-008 | T2, after cycle 2 | CATS-008_T2 | SRR33483267 |
| CATS-008 | T3, progression | CATS-008_T3 | SRR33483266 |
| CATS-023 | T0, baseline | CATS-023_t0 | SRR33483288 |
| CATS-023 | T1, after cycle 1 | CATS-023_t1 | SRR33483287 |
| CATS-023 | T2, after cycle 2 | CATS-023_t2 | SRR33483286 |
| CATS-023 | T3, progression | CATS-023_t3 | SRR33483285 |

The run metadata and SAMURAI input samplesheet are in the metadata directory. The accession list used to obtain the FASTQ files is in data/SRR_Acc_List.txt. The list contains one unique SRA run for each samplesheet row.

## Pipeline and configuration

The analysis uses SAMURAI v1.5.0 with the liquid_biopsy workflow and ichorCNA. The run script pins the SAMURAI release and applies two configuration files:

- config/samurai.config contains analysis parameters and ichorCNA reference paths.
- config/my_laptop.config contains local CPU, memory, and concurrency limits.
- scripts/run_samurai.sh launches the pipeline and writes timestamped reports.

SAMURAI is retrieved by Nextflow from its upstream repository; its pipeline source is not included here. The FASTQ files and large analysis outputs are not stored in Git. See docs/data_acquisition.md for downloading the SRA data and docs/running_samurai.md for the run details and interpretation limits.

## Repository layout and execution

Clone this repository and use its root as the working directory. The launcher, samplesheet, and acquisition instructions resolve project paths from this repository root. Before running SAMURAI, download the FASTQ files into data/fastq/ as described in docs/data_acquisition.md. The expected analysis output is samurai_output/.

Large FASTQ, SRA, BAM, and pipeline output files are excluded by .gitignore.
Before each SAMURAI run, the launcher uses Python 3 to check required repository
files, FASTQ path formats and accession consistency. The launcher passes
`--check-fastq` to require each FASTQ file to exist and be a readable,
nonempty regular file. It stops before launching Nextflow if validation fails.

GitHub Actions runs the validator without `--check-fastq` and lints the launcher
when a push or pull request changes SAMURAI metadata, configuration,
the launcher, its validator
or the validation workflow. A separate workflow checks local Markdown links
on every push and pull request.

## Compare existing ichorCNA results

The comparison workflow was tested with Nextflow 26.04.6, which uses DSL2 by default.

### Run with Docker

Install Nextflow and Docker on the host and start Docker. From the repository
root, build the local runtime image once, then run the comparison on existing
ichorCNA outputs. Nextflow stages the Python scripts and input files at runtime.

```bash
docker build --target runtime -t sclc-cna:runtime-1.0.0 .

nextflow run compare_segments.nf -profile docker \
    --input_dir samurai_output/ichorcna \
    --sample_sheet metadata/longitudinal_samples.tsv \
    --bin_size_bp 500000 \
    --outdir results \
    -resume
```

For native execution, omit `-profile docker` and use Python 3.14.6 on the host
to match the container. The comparison and validation scripts currently use
only the Python standard library.

### Run the Python tests

The test image extends the runtime image with pytest and its dependencies.
Run these commands from the repository root. The tests use synthetic data
and write temporary files inside the container.

```bash
docker build --target test -t sclc-cna:test-1.0.0 .
docker run --rm -v "$PWD:/project:ro" -w /project sclc-cna:test-1.0.0 \
    python3 -m pytest -p no:cacheprovider -q tests
```

### Update dependencies

The [Dockerfile](Dockerfile) pins the Python base image by digest and installs
`procps` for Nextflow task metrics. Add shared dependencies to the runtime
stage and pin test-only packages in [requirements-test.txt](requirements-test.txt).
After runtime changes, bump both image tags here and the runtime tag in
[nextflow.config](nextflow.config) so `-resume` uses the new environment.
Rebuild both targets and rerun the tests.

### Comparison outputs

The workflow writes one harmonized TSV per patient. `interval_num_mark` counts bin positions in
the shared interval. Each sample's `interval_usable_bins` counts bins with finite `logR`.
`interval_median_logR` summarizes those values and is `NA` when there are none. Use the
median to assess the local signal alongside the usable-bin count. The usable fraction can
be calculated as `interval_usable_bins / interval_num_mark`.

Each row retains the original and corrected ichorCNA calls and copy numbers, with
`segment_start`, `segment_end`, and `segment_num_mark` describing the source segment.
The corrected calls are used for comparison. The interval median is a QC measurement.

Nextflow validates the sample sheet at startup and runs one mandatory validation task and
one comparison task per patient. Each patient has a report at
`validation/per_patient/<patient_id>.validation.json` under the output directory. The combined
report at `validation/cohort.validation.json` checks that all patients use the same bin width
and summarizes the checks and counts from their reports.

When adding a patient, rerun from the same launch directory with `-resume`. Nextflow reuses
the validation and comparison tasks for patients whose inputs and task code are unchanged,
and rebuilds the combined report. Keep `.nextflow/cache` and the `work/` directory so the
cached tasks and their outputs remain available.

With no sample sheet, the workflow uses the eight pilot samples. For another cohort, supply
`--sample_sheet` with a TSV containing `patient_id`, `sample_id`, and `time_point`.
List each patient's samples in chronological order and name the ichorCNA files
`<sample_id>.seg.txt` and `<sample_id>.cna.seg`. If `--bin_size_bp` is omitted, the script infers
the width from the bin-level files and checks that the coordinates share a common grid.

For a standalone report, run `python3 scripts/validate_longitudinal_inputs.py` with
`--input-dir` and `--validation-report`. A standalone comparison with
`python3 scripts/compare_longitudinal_segments.py --input-dir samurai_output/ichorcna --output-dir results`
validates the inputs once before comparing them.

## Data source

Pasello et al. (2025), CATS/ML43257 study:
https://doi.org/10.1186/s13046-025-03434-3

NCBI BioProject PRJNA1260986:
https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1260986
