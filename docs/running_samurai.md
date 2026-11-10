# Pilot Run of the SAMURAI sWGS CNA Pipeline

## Introduction

This document records a pilot run of the SAMURAI pipeline using eight longitudinal cfDNA shallow whole-genome sequencing (sWGS) samples from two patients, CATS-008 and CATS-023, in the CATS/ML43257 extensive-stage small-cell lung cancer (SCLC) study (BioProject PRJNA1260986). Each patient has samples from baseline (T0), after treatment cycles 1 and 2 (T1 and T2), and disease progression (T3). The eight samples were included together in one SAMURAI run.

The purpose of this pilot is to test SAMURAI with multiple patients, verify input preparation and execution settings, examine the generated output files, and identify potential problems before analyzing the complete dataset.

## Software and pipeline version

Copy-number analysis is performed using **SAMURAI v1.5.0** (commit `1386fb2bab8f5c28ca733f51fe8326b8f5692478`) with the `liquid_biopsy` workflow and the ichorCNA caller.

The principal software environment used for the pilot is:

- SAMURAI: `v1.5.0`
- SAMURAI commit: `1386fb2bab8f5c28ca733f51fe8326b8f5692478`
- Nextflow: `26.04.6`
- Nextflow syntax parser: `v1`
- Docker Engine: `29.8.0`
- nf-schema: `2.4.2`, loaded by SAMURAI v1.5.0

Exact software versions reported by the completed run will be retained for reproducibility, including:

```text
samurai_output/pipeline_info/nf-hrsc_software_mqc_versions.yml
```

## Input samples

The SAMURAI samplesheet is stored at [metadata/samplesheet.csv](../metadata/samplesheet.csv). It contains four time points for each of two patients:

| Patient | Time point | Samplesheet ID | SRA run |
|---|---|---|---|
| CATS-008 | T0 (baseline) | `CATS-008_T0` | `SRR33483269` |
| CATS-008 | T1 (after cycle 1) | `CATS-008_T1` | `SRR33483268` |
| CATS-008 | T2 (after cycle 2) | `CATS-008_T2` | `SRR33483267` |
| CATS-008 | T3 (progression) | `CATS-008_T3` | `SRR33483266` |
| CATS-023 | T0 (baseline) | `CATS-023_t0` | `SRR33483288` |
| CATS-023 | T1 (after cycle 1) | `CATS-023_t1` | `SRR33483287` |
| CATS-023 | T2 (after cycle 2) | `CATS-023_t2` | `SRR33483286` |
| CATS-023 | T3 (progression) | `CATS-023_t3` | `SRR33483285` |

All eight sequencing libraries are single-end. The `sample` identifiers encode patient and time point; explicit biological metadata will remain separate for downstream longitudinal analyses. The eight samples were processed together in one completed SAMURAI run.

## SAMURAI analysis configuration

Analysis parameters are stored in [config/samurai.config](../config/samurai.config).

The analysis uses SAMURAI v1.5.0's bundled ichorCNA panel of normals (PoN) and reference annotation files. The selected PoN is `HD_ULP_PoN_hg38_500kb_median_normAutosome_median.rds`, used with its hg38 500-kb GC and mappability tracks.

### PoN rationale and limitations

ichorCNA recommends using normal samples processed and sequenced similarly to the cancer cfDNA samples when available, because a study-specific PoN may reduce technical noise; a PoN is optional in ichorCNA [1]. Published descriptions identify the ichorCNA resource as a panel derived from 27 healthy-donor cfDNA samples [2, 3]. The original study reports KAPA Hyper Prep libraries with custom adapters, sequenced as 100-bp paired-end reads on an Illumina HiSeq 2500 [2].

The PoN and this analysis use hg38 and 500-kb bins. The PoN source and CATS both use plasma cfDNA and low-pass WGS. However, the source study used HiSeq 2500 paired-end 100-bp reads, whereas CATS WGS records report NextSeq 550 single-end 75-bp reads [2, 4, 5]. The available CATS metadata does not identify the library-preparation kit, so compatibility on that feature cannot be assessed. Although published papers describe the 27-donor resource, the ichorCNA package documentation does not provide sample-level metadata or fully document how this specific hg38 PoN file was generated. Searches identified healthy-donor plasma cfDNA WGS datasets, but the datasets found were access-controlled and/or lacked enough public protocol metadata to verify a close match to CATS [7, 8]. No publicly accessible ready-to-use PoN with a verified close protocol match was identified. The bundled PoN is therefore used as the available reference, with its protocol differences acknowledged as a limitation.

There is additional supporting evidence for using the bundled PoN: a 2024 assay-validation study created a separate PoN from 20 healthy donors sequenced on NovaSeq and reported similar noise-reduction performance to the ichorCNA-bundled PoN [6]. This supports the bundled PoN's usefulness across sequencing setups, but does not establish an exact match to CATS. The remaining protocol uncertainty should be considered when interpreting the complete-cohort analysis.

### Reference genome

I chose genome = 'GATK_GRCh38' instead of SAMURAI's default genome = 'hg38' because the bundled ichorCNA resources are more directly compatible with the Broad/GATK GRCh38 reference. In particular, the ichorCNA mappability track was generated from Homo_sapiens_assembly38.fasta, and I confirmed experimentally that the bundled gc_hg38_500kb.wig is identical to a GC track generated from SAMURAI's GATK_GRCh38 FASTA. The supporting comparison notes are not included in this repository.

### Aligner

The aligner used in the original CATS analysis was not specified. Therefore, **BWA-MEM2** was selected because it is the optimized successor to BWA-MEM and provides substantially faster alignment while retaining the same general alignment approach.

Using BWA-MEM2 with the prebuilt index avoids generating the memory-intensive index locally.

### Genomic bin size

The original CATS paper did not report the genomic bin size used for sWGS CNA analysis. Therefore, a bin size of **500 kb** was selected.

A 500-kb bin size was the default in contemporaneous SAMURAI v1.0.x configurations and remains the default in SAMURAI v1.5.0.

### GISTIC

GISTIC is enabled for workflow testing:

```nextflow
run_gistic = true
gistic_broad_analysis = true
```

Broad-event analysis is enabled by gistic_broad_analysis = true to examine broad chromosome-level CNAs alongside focal recurrent CNAs. With only two patients, the pilot's GISTIC results are for workflow testing and cannot support reliable recurrence claims. Run GISTIC separately for each time point in both the pilot and complete analysis, so each patient contributes at most one sample per run.

### Pipeline-specific overrides

SAMURAI v1.5.0 assigns `ext.when` directly from the default values of `compute_cinmetrics` and `run_gistic`, so those process gates can remain false even when the project-specific configuration sets the parameters to true. The `config/samurai.config` file uses closures (`ext.when = { params.compute_cinmetrics }` and `ext.when = { params.run_gistic }`) so each process checks the configured parameter value when it is evaluated.

- **CINmetrics:** A closure-based `ext.when` override is applied to `COMPUTE_CINMETRICS`.
- **GISTIC:** Closure overrides are also applied to `GISTIC2`, `ASSEMBLE_GISTIC_OUTPUT`, and `MAFTOOLS`.
- **Picard WGS coverage metrics:** The CATS libraries are single-end, but Picard `CollectWgsMetrics` defaults to excluding unpaired reads. The config passes `--COUNT_UNPAIRED true` so coverage metrics such as `MEAN_COVERAGE` and `PCT_1X` count these reads. This affects QC reporting, not CNA calling. The updated metrics should be checked after rerunning.

The overrides target the fully qualified SAMURAI v1.5.0 processes `DINCALCILAB_SAMURAI:SAMURAI:COMPUTE_CINMETRICS`, `DINCALCILAB_SAMURAI:SAMURAI:RUN_GISTIC:GISTIC2`, `DINCALCILAB_SAMURAI:SAMURAI:RUN_GISTIC:ASSEMBLE_GISTIC_OUTPUT`, `DINCALCILAB_SAMURAI:SAMURAI:RUN_GISTIC:MAFTOOLS`, and `DINCALCILAB_SAMURAI:SAMURAI:BAM_QC_PICARD:PICARD_COLLECTWGSMETRICS`.

## Local execution configuration

Laptop-specific resource limits are stored separately in [`config/my_laptop.config`](../config/my_laptop.config).

Because the pilot is being run on a personal laptop, general process resources are limited to 8 CPUs and 13 GB of RAM. BWA-MEM2 is assigned 1 CPU and 13 GB of RAM. Concurrency is restricted to one task at a time to reduce memory pressure and lower the risk of the operating system terminating the run.

These settings control computational resources only and do not alter the scientific analysis parameters.

## Execution script

The SAMURAI command is stored in [scripts/run_samurai.sh](../scripts/run_samurai.sh)

The `-r v1.5.0` option pins the analysis to the SAMURAI v1.5.0 release rather than the changing default branch.

Nextflow's Java heap is limited to 1 GB to prevent the workflow coordinator from competing unnecessarily with memory-intensive analysis tasks on the laptop.

The two custom configuration files separate scientific analysis parameters from machine-specific resource settings:

- `samurai.config`: genome, aligner, CNA caller, bin size, and ichorCNA references
- `my_laptop.config`: executor, CPU and memory limits, BWA-MEM2 resources, and concurrency

## Running the pilot

From the root of the `sclc-cfdna-swgs-cna` repository:

```bash
cd ~/Documents/repos/sclc-cfdna-swgs-cna

./scripts/run_samurai.sh
```

The expected output directory is:

```text
samurai_output/
```

## Reproducibility

The analysis is pinned to:

```text
SAMURAI v1.5.0
commit 1386fb2bab8f5c28ca733f51fe8326b8f5692478
Nextflow 26.04.6
NXF_SYNTAX_PARSER=v1
```

The SAMURAI source is retrieved by Nextflow from the upstream repository. A source archive and checksum from the completed run are not included in this repository; the release and commit above identify the version used.

## Scope of the pilot

This pilot is intended to:

1. confirm that all eight single-end cfDNA sWGS FASTQ files from two patients can be processed together;
2. verify alignment, BAM processing, read counting, and ichorCNA execution across the samples;
3. inspect tumor-fraction and CNA outputs, including longitudinal profiles for each patient;
4. document the generated files and their relationships;
5. evaluate computational resource requirements on the local laptop; and
6. identify configuration or data-quality problems before running the complete cohort.

This two-patient pilot is intended for workflow validation and descriptive inspection. It is too small for robust biological conclusions or cohort-level claims about longitudinal CNA evolution or treatment resistance.

## References

1. ichorCNA. [Create Panel of Normals documentation](https://github.com/broadinstitute/ichorCNA/wiki/Create-Panel-of-Normals).
2. Adalsteinsson et al. (2017). [Scalable whole-exome sequencing of cell-free DNA reveals high concordance with metastatic tumors](https://doi.org/10.1038/s41467-017-00965-y).
3. Viswanathan et al. (2018). [Structural Alterations Driving Castration-Resistant Prostate Cancer Revealed by Linked-Read Genome Sequencing](https://pmc.ncbi.nlm.nih.gov/articles/PMC6046279/).
4. Pasello et al. (2025). [Baseline levels and dynamic changes of cfDNA, tumor fraction and mutations to anticipate the clinical course of small cell lung cancer patients treated with first-line atezolizumab and chemotherapy](https://doi.org/10.1186/s13046-025-03434-3).
5. NCBI BioProject [PRJNA1260986](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1260986), including SRA run metadata.
6. Rickles-Young et al. (2024). [Assay Validation of Cell-Free DNA Shallow Whole-Genome Sequencing to Determine Tumor Fraction in Advanced Cancers](https://pmc.ncbi.nlm.nih.gov/articles/PMC11090203/).
7. European Genome-phenome Archive. [Low coverage sequencing of plasma from healthy individuals](https://ega-archive.org/datasets/EGAD50000000804).
8. European Genome-phenome Archive. [Low coverage WGS from plasma DNA](https://ega-archive.org/datasets/EGAD00001002215).