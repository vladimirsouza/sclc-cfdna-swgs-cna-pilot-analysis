FROM python:3.14.6-slim-trixie@sha256:7bec7ddcddeff7975d6ba9b4be7dd6f6b2f55e7491539145e2978f7f97ce9144 AS runtime

# Nextflow uses ps for task resource metrics. Analysis uses the Python standard library.
RUN apt-get update \
    && apt-get install -y --no-install-recommends procps=2:4.0.4-9 \
    && rm -rf /var/lib/apt/lists/*

# Avoid generating bytecode caches for short-lived Nextflow tasks.
ENV PYTHONDONTWRITEBYTECODE=1

# Keep testing dependencies out of the analysis image.
FROM runtime AS test
COPY requirements-test.txt /tmp/requirements-test.txt
RUN python3 -m pip install --no-cache-dir --only-binary=:all: -r /tmp/requirements-test.txt \
    && python3 -m pip check
