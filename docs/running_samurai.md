# Pilot Run of the SAMURAI sWGS CNA Pipeline

## Introduction

This document records a pilot run of the SAMURAI pipeline using four longitudinal cfDNA shallow whole-genome sequencing (sWGS) samples from patient CATS-008 in the CATS/ML43257 extensive-stage small-cell lung cancer (SCLC) study (BioProject PRJNA1260986):

- **SRR33483269**: baseline (T0)
- **SRR33483268**: after cycle 1 (T1)
- **SRR33483267**: after cycle 2 (T2)
- **SRR33483266**: disease progression (T3)

The purpose of this pilot is to test the SAMURAI workflow, verify input preparation and execution settings, examine the generated output files, and identify potential problems before analyzing the complete dataset.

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
pilot_analysis/samurai_output/pipeline_info/nf-hrsc_software_mqc_versions.yml
```

## Input samples

The SAMURAI samplesheet is stored at [pilot_analysis/metadata/samplesheet.csv](../metadata/samplesheet.csv).

The sequencing libraries are single-end. The `sample` identifiers encode the longitudinal timepoint so that the resulting SAMURAI outputs can be associated with baseline (T0), post-cycle 1 (T1), post-cycle 2 (T2), and progression (T3) samples.

Additional biological metadata, including explicit patient and timepoint fields, will be maintained separately for downstream longitudinal analyses rather than added to the SAMURAI samplesheet.

## SAMURAI analysis configuration

Analysis parameters are stored in [pilot_analysis/config/samurai.config](../config/samurai.config).

The analysis uses SAMURAI v1.5.0's bundled ichorCNA panel of normals (PoN) and reference annotation files. The selected PoN is `HD_ULP_PoN_hg38_500kb_median_normAutosome_median.rds`, used with its hg38 500-kb GC and mappability tracks.

### PoN rationale and limitations

ichorCNA recommends using normal samples processed and sequenced similarly to the cancer cfDNA samples when available, because a study-specific PoN may reduce technical noise; a PoN is optional in ichorCNA [1]. Published descriptions identify the ichorCNA resource as a panel derived from 27 healthy-donor cfDNA samples [2, 3]. The original study reports KAPA Hyper Prep libraries with custom adapters, sequenced as 100-bp paired-end reads on an Illumina HiSeq 2500 [2].

The PoN and this analysis use hg38 and 500-kb bins. The PoN source and CATS both use plasma cfDNA and low-pass WGS. However, the source study used HiSeq 2500 paired-end 100-bp reads, whereas CATS WGS records report NextSeq 550 single-end 75-bp reads [2, 4, 5]. The available CATS metadata does not identify the library-preparation kit, so compatibility on that feature cannot be assessed. Although published papers describe the 27-donor resource, the ichorCNA package documentation does not provide sample-level metadata or fully document how this specific hg38 PoN file was generated. Searches identified healthy-donor plasma cfDNA WGS datasets, but the datasets found were access-controlled and/or lacked enough public protocol metadata to verify a close match to CATS [7, 8]. No publicly accessible ready-to-use PoN with a verified close protocol match was identified. The bundled PoN is therefore used as the available reference, with its protocol differences acknowledged as a limitation.

There is additional supporting evidence for using the bundled PoN: a 2024 assay-validation study created a separate PoN from 20 healthy donors sequenced on NovaSeq and reported similar noise-reduction performance to the ichorCNA-bundled PoN [6]. This supports the bundled PoN's usefulness across sequencing setups, but does not establish an exact match to CATS. The remaining protocol uncertainty should be considered when interpreting the complete-cohort analysis.

### Reference genome

I chose genome = 'GATK_GRCh38' instead of SAMURAI’s default genome = 'hg38' because the bundled ichorCNA resources are more directly compatible with the Broad/GATK GRCh38 reference. In particular, the ichorCNA mappability track was generated from Homo_sapiens_assembly38.fasta, and I confirmed experimentally that the bundled gc_hg38_500kb.wig is identical to a GC track generated from SAMURAI’s GATK_GRCh38 FASTA (see [docs/test_gc_reference.md](../../docs/test_gc_reference.md)).

### Aligner

The aligner used in the original CATS analysis was not specified. Therefore, **BWA-MEM2** was selected because it is the optimized successor to BWA-MEM and provides substantially faster alignment while retaining the same general alignment approach.

Using BWA-MEM2 with the prebuilt index avoids generating the memory-intensive index locally.

### Genomic bin size

The original CATS paper did not report the genomic bin size used for sWGS CNA analysis. Therefore, a bin size of **500 kb** was selected.

A 500-kb bin size was the default in contemporaneous SAMURAI v1.0.x configurations and remains the default in SAMURAI v1.5.0.

### GISTIC

GISTIC is disabled for this pilot:

```nextflow
run_gistic = false
```

The pilot contains four longitudinal samples from one patient and is intended to test and describe per-sample CNA profiles over time, not to identify recurrent CNA regions across a cohort.

### Pipeline-specific metric overrides

Two process-level overrides are included in `samurai.config`:

- **CINmetrics:** The first run reported `compute_cinmetrics = true`, but `COMPUTE_CINMETRICS` had no trace entry and produced no output. The config now explicitly enables this process with `ext.when = true`. This produces supplementary summary scores from the ichorCNA segmentation; it does not change CNA calls.
- **Picard WGS coverage metrics:** The CATS libraries are single-end, but Picard `CollectWgsMetrics` defaults to excluding unpaired reads. The config passes `--COUNT_UNPAIRED true` so coverage metrics such as `MEAN_COVERAGE` and `PCT_1X` count these reads. This affects QC reporting, not CNA calling. The updated metrics should be checked after rerunning.

The overrides target the fully qualified SAMURAI v1.5.0 processes `DINCALCILAB_SAMURAI:SAMURAI:COMPUTE_CINMETRICS` and `DINCALCILAB_SAMURAI:SAMURAI:BAM_QC_PICARD:PICARD_COLLECTWGSMETRICS`, respectively.

## Local execution configuration

Laptop-specific resource limits are stored separately in [`pilot_analysis/config/my_laptop.config`](../config/my_laptop.config).

Because the pilot is being run on a personal laptop, general process resources are limited to 8 CPUs and 13 GB of RAM. BWA-MEM2 is assigned 1 CPU and 13 GB of RAM. Concurrency is restricted to one task at a time to reduce memory pressure and lower the risk of the operating system terminating the run.

These settings control computational resources only and do not alter the scientific analysis parameters.

## Execution script

The SAMURAI command is stored in [pilot_analysis/scripts/run_samurai.sh](../scripts/run_samurai.sh)

The `-r v1.5.0` option pins the analysis to the SAMURAI v1.5.0 release rather than the changing default branch.

Nextflow’s Java heap is limited to 1 GB to prevent the workflow coordinator from competing unnecessarily with memory-intensive analysis tasks on the laptop.

The two custom configuration files separate scientific analysis parameters from machine-specific resource settings:

```text
samurai.config
    └── genome, aligner, CNA caller, bin size, ichorCNA references

my_laptop.config
    └── executor, CPU and memory limits, BWA-MEM2 resources, concurrency
```

## Running the pilot

From the root of the `sclc-cfdna-swgs-cna` repository:

```bash
cd ~/Documents/repos/sclc-cfdna-swgs-cna

./pilot_analysis/scripts/run_samurai.sh
```

The expected output directory is:

```text
pilot_analysis/samurai_output/
```

## Reproducibility

The analysis is pinned to:

```text
SAMURAI v1.5.0
commit 1386fb2bab8f5c28ca733f51fe8326b8f5692478
Nextflow 26.04.6
NXF_SYNTAX_PARSER=v1
```

A frozen source snapshot of SAMURAI v1.5.0 and its SHA-256 checksum are also retained in:

```text
software/
├── samurai-v1.5.0.tar.gz
└── samurai-v1.5.0.sha256
```

This preserves the exact SAMURAI source used for the analysis independently of future changes to the upstream GitHub repository.

## Scope of the pilot

This pilot is intended to:

1. confirm that the four single-end cfDNA sWGS FASTQ files can be processed successfully;
2. verify alignment, BAM processing, read counting, and ichorCNA execution;
3. inspect tumor-fraction and CNA outputs;
4. document the generated files and their relationships;
5. evaluate computational resource requirements on the local laptop; and
6. identify configuration or data-quality problems before running the complete cohort.

No biological conclusions regarding longitudinal CNA evolution or treatment resistance will be drawn from this single-patient pilot.

## References

1. ichorCNA. [Create Panel of Normals documentation](https://github.com/broadinstitute/ichorCNA/wiki/Create-Panel-of-Normals).
2. Adalsteinsson et al. (2017). [Scalable whole-exome sequencing of cell-free DNA reveals high concordance with metastatic tumors](https://doi.org/10.1038/s41467-017-00965-y).
3. Viswanathan et al. (2018). [Structural Alterations Driving Castration-Resistant Prostate Cancer Revealed by Linked-Read Genome Sequencing](https://pmc.ncbi.nlm.nih.gov/articles/PMC6046279/).
4. Pasello et al. (2025). [Baseline levels and dynamic changes of cfDNA, tumor fraction and mutations to anticipate the clinical course of small cell lung cancer patients treated with first-line atezolizumab and chemotherapy](https://doi.org/10.1186/s13046-025-03434-3).
5. NCBI BioProject [PRJNA1260986](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1260986), including SRA run metadata.
6. Rickles-Young et al. (2024). [Assay Validation of Cell-Free DNA Shallow Whole-Genome Sequencing to Determine Tumor Fraction in Advanced Cancers](https://pmc.ncbi.nlm.nih.gov/articles/PMC11090203/).
7. European Genome-phenome Archive. [Low coverage sequencing of plasma from healthy individuals](https://ega-archive.org/datasets/EGAD50000000804).
8. European Genome-phenome Archive. [Low coverage WGS from plasma DNA](https://ega-archive.org/datasets/EGAD00001002215).