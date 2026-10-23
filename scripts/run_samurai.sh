#!/usr/bin/env bash
set -euo pipefail

mkdir -p pilot_analysis/pipeline_info

RUN_TIMESTAMP=$(date '+%Y-%m-%d_%H-%M-%S')

# Limit Nextflow's own Java memory before launching
export NXF_OPTS='-Xms256m -Xmx1g'

NXF_SYNTAX_PARSER=v1 nextflow run dincalcilab/samurai \
    -r v1.5.0 \
    --input pilot_analysis/metadata/samplesheet.csv \
    --outdir pilot_analysis/samurai_output \
    -profile docker \
    -c pilot_analysis/config/samurai.config \
    -c pilot_analysis/config/my_laptop.config \
    -with-dag "pilot_analysis/pipeline_info/dag_${RUN_TIMESTAMP}.html" \
    -with-report "pilot_analysis/pipeline_info/report_${RUN_TIMESTAMP}.html" \
    -with-timeline "pilot_analysis/pipeline_info/timeline_${RUN_TIMESTAMP}.html" \
    -resume
