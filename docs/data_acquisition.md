# Pilot data acquisition and sample selection

For an initial local test of the SAMURAI liquid-biopsy workflow, two longitudinal sWGS samples from patient **CATS-008** were selected from the Pasello et al. dataset: **T0**, collected at baseline before treatment, and **T3**, collected at disease progression. These samples were chosen because they represent the two key timepoints for the planned longitudinal CNA analysis and both have high reported tumor fractions (**77.03% at T0 and 65.21% at T3**). The strong tumor-derived DNA signal should facilitate CNA detection and makes this pair suitable for verifying that SAMURAI and ichorCNA produce biologically plausible outputs before scaling the analysis to the full cohort.

The corresponding SRA runs were downloaded using the **NCBI SRA Toolkit**, as shown in the code bellow. Because the sWGS libraries are single-end, one FASTQ file was generated per run (`--split-files` fag not provided). Only the compressed FASTQ files were retained for downstream analysis.

Content of `SRR_Acc_List.txt`:

```
$ cat pilot_analysis/data/SRR_Acc_List.txt 
SRR33483269
SRR33483266
```

Script to download pilot data:

```
DATA_DIR=pilot_analysis/data

mkdir -p ${DATA_DIR}/fastq
mkdir -p ${DATA_DIR}/tmp

# Download all SRA runs
prefetch --option-file ${DATA_DIR}/SRR_Acc_List.txt -O ${DATA_DIR}/fastq/

# Convert, compress, verify, and delete SRA files
while read -r SRR      # -r is to read each line exactly as written instead of escape characters
do
    [ -z "$SRR" ] && continue    # skip blank lines in SRR_Acc_List.txt

    echo "=== Processing $SRR ==="

    # Convert SRA to FASTQ
    fasterq-dump "$SRR" \
        --threads 8 \
        --outdir ${DATA_DIR}/fastq \
        --temp ${DATA_DIR}/tmp

    # Compress FASTQ
    pigz -p 4 "${DATA_DIR}/fastq/${SRR}.fastq"     # this will delete the origianl file

    # Verify compressed FASTQ
    if pigz -t "${DATA_DIR}/fastq/${SRR}.fastq.gz"
    then
        echo "$SRR FASTQ verified successfully."

        # Delete downloaded SRA directory
        rm -r "${DATA_DIR}/fastq/${SRR}"

        echo "$SRR SRA files deleted."
    else
        echo "ERROR: ${SRR}.fastq.gz failed verification."
        echo "SRA files were NOT deleted."
        exit 1
    fi

    echo "=== Finished $SRR ==="

done < ${DATA_DIR}/SRR_Acc_List.txt
```

This initial analysis is intended as a **technical pilot rather than a biological comparison**: its purpose is to validate data handling, alignment, quality-control outputs, CNA calling, and tumor-fraction estimation on a resource-limited local computer before applying the workflow to all suitable longitudinal samples using larger computational resources.
