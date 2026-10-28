#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

mkdir -p pipeline_info

RUN_TIMESTAMP=$(date '+%Y-%m-%d_%H-%M-%S')

# Limit Nextflow's own Java memory before launching
export NXF_OPTS='-Xms256m -Xmx1g'

NXF_SYNTAX_PARSER=v1 nextflow run dincalcilab/samurai \
    -r v1.5.0 \
    --input metadata/samplesheet.csv \
    --outdir samurai_output \
    -profile docker \
    -c config/samurai.config \
    -c config/my_laptop.config \
    -with-dag "pipeline_info/dag_${RUN_TIMESTAMP}.html" \
    -with-report "pipeline_info/report_${RUN_TIMESTAMP}.html" \
    -with-timeline "pipeline_info/timeline_${RUN_TIMESTAMP}.html" \
    -resume
