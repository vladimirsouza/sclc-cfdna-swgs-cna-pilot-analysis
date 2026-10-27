# Pilot Data Acquisition and Sample Selection

## Purpose

The pilot uses eight single-end cfDNA shallow whole-genome sequencing (sWGS) runs from the CATS/ML43257 SCLC study (BioProject PRJNA1260986). The runs come from two patients, CATS-008 and CATS-023, with samples at baseline (T0), after cycles 1 and 2 (T1 and T2), and disease progression (T3).

The eight samples are used together in the SAMURAI pilot to check data preparation, workflow execution, quality-control outputs, CNA calling, and tumor-fraction estimation. This is a technical pilot with two patients, not a cohort-level biological comparison.

## Selected samples and SRA runs

| Patient | Time point | Samplesheet ID | SRA run |
|---|---|---|---|
| CATS-008 | T0, baseline | CATS-008_T0 | SRR33483269 |
| CATS-008 | T1, after cycle 1 | CATS-008_T1 | SRR33483268 |
| CATS-008 | T2, after cycle 2 | CATS-008_T2 | SRR33483267 |
| CATS-008 | T3, progression | CATS-008_T3 | SRR33483266 |
| CATS-023 | T0, baseline | CATS-023_t0 | SRR33483288 |
| CATS-023 | T1, after cycle 1 | CATS-023_t1 | SRR33483287 |
| CATS-023 | T2, after cycle 2 | CATS-023_t2 | SRR33483286 |
| CATS-023 | T3, progression | CATS-023_t3 | SRR33483285 |

The same eight runs are listed once each in data/SRR_Acc_List.txt. Their metadata are recorded in metadata/SraRunTable.csv, and metadata/samplesheet.csv maps each run to its FASTQ path and SAMURAI sample ID.

## Requirements

Install the NCBI SRA Toolkit, which provides prefetch and fasterq-dump, and pigz for FASTQ compression and integrity checks. Confirm that these commands are available in your shell before downloading.

The instructions below assume this pilot directory is located at pilot_analysis/ inside the larger sclc-cfdna-swgs-cna working repository. Run the commands from the root of that parent repository so the paths match the samplesheet and run script.

## Download and prepare the FASTQ files

From the parent repository root, run:

~~~bash
set -euo pipefail

DATA_DIR="pilot_analysis/data"
FASTQ_DIR="$DATA_DIR/fastq"
TMP_DIR="$DATA_DIR/tmp"

mkdir -p "$FASTQ_DIR" "$TMP_DIR"

# Download the runs listed in the pilot accession file to the SRA Toolkit cache.
prefetch --option-file "$DATA_DIR/SRR_Acc_List.txt"

# Convert each single-end SRA run to FASTQ, compress it, and check the compressed file.
while IFS= read -r SRR || [[ -n "$SRR" ]]; do
    [[ -z "$SRR" ]] && continue

    echo "=== Processing $SRR ==="

    fasterq-dump "$SRR" \
        --threads 8 \
        --outdir "$FASTQ_DIR" \
        --temp "$TMP_DIR"

    pigz -p 4 "$FASTQ_DIR/$SRR.fastq"
    pigz -t "$FASTQ_DIR/$SRR.fastq.gz"

    echo "Verified $FASTQ_DIR/$SRR.fastq.gz"
done < "$DATA_DIR/SRR_Acc_List.txt"
~~~

Because the libraries are single-end, each run is expected to produce one file named SRR_ACCESSION.fastq.gz. The resulting paths should match the entries in metadata/samplesheet.csv.

## Data handling

The repository ignores raw FASTQ and SRA files, temporary downloads, and pipeline outputs. Keep these large files out of Git. Before launching SAMURAI, confirm that all eight FASTQ files exist at the paths listed in the samplesheet.

The corresponding SAMURAI run and configuration details are documented in running_samurai.md.
