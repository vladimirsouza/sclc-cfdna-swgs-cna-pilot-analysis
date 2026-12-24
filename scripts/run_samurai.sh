#!/usr/bin/env bash
set -euo pipefail

PILOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Stop before launching Nextflow if the local reads or study metadata fail validation.
python3 "${PILOT_DIR}/scripts/validate_samurai_inputs.py" --check-fastq

mkdir -p "${PILOT_DIR}/pipeline_info"

RUN_TIMESTAMP=$(date '+%Y-%m-%d_%H-%M-%S')

# Limit Nextflow's own Java memory before launching
export NXF_OPTS='-Xms256m -Xmx1g'

# Use the legacy Nextflow parser for compatibility with SAMURAI v1.5.0.
NXF_SYNTAX_PARSER=v1 nextflow run dincalcilab/samurai \
    -r v1.5.0 \
    --input "${PILOT_DIR}/metadata/samplesheet.csv" \
    --outdir "${PILOT_DIR}/samurai_output" \
    -profile docker \
    -c "${PILOT_DIR}/config/samurai.config" \
    -c "${PILOT_DIR}/config/my_laptop.config" \
    -with-dag "${PILOT_DIR}/pipeline_info/dag_${RUN_TIMESTAMP}.html" \
    -with-report "${PILOT_DIR}/pipeline_info/report_${RUN_TIMESTAMP}.html" \
    -with-timeline "${PILOT_DIR}/pipeline_info/timeline_${RUN_TIMESTAMP}.html" \
    -resume
