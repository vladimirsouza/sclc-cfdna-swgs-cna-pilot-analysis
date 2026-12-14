#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

nextflow run compare_segments.nf \
    --input_dir samurai_output/ichorcna \
    --sample_sheet metadata/longitudinal_samples.tsv \
    --bin_size_bp 500000 \
    --outdir results/result_20261212_2027 \
    -resume
