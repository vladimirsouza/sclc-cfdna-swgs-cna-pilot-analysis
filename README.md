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

This pilot directory is used as pilot_analysis/ within the larger sclc-cfdna-swgs-cna working repository. The samplesheet and run script use paths relative to that parent working directory. Follow the instructions in docs/data_acquisition.md and docs/running_samurai.md when setting up or running the analysis.

The expected analysis output is pilot_analysis/samurai_output/. Large FASTQ, SRA, BAM, and pipeline output files are excluded by .gitignore.

## Data source

Pasello et al. (2025), CATS/ML43257 study:
https://doi.org/10.1186/s13046-025-03434-3

NCBI BioProject PRJNA1260986:
https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1260986
