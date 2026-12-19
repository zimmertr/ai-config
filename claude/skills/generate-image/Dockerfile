# Runs imagegen.py. Built by run.sh on first use, and again whenever this file changes.
FROM mirror.gcr.io/library/python:3.15-slim@sha256:b70a7fb3e60ceaf202ec9643be7d05cfddd334840ec58c54cda64242d743e41d
# The base image lags Debian's security fixes, and the docker-build check
# refuses a fixable High.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --disable-pip-version-check pillow==13.0.0 numpy==2.5.5
WORKDIR /work
