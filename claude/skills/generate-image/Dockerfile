# Runs imagegen.py. Built by run.sh on first use, and again whenever this file changes.
FROM mirror.gcr.io/library/python:3.15-slim@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a
# The base image lags Debian's security fixes, and the docker-build check
# refuses a fixable High.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --disable-pip-version-check pillow==13.0.0 numpy==2.5.5
WORKDIR /work
