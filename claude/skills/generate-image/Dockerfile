# Runs imagegen.py. Built by run.sh on first use, and again whenever this file changes.
FROM mirror.gcr.io/library/python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
RUN pip install --no-cache-dir --disable-pip-version-check pillow==11.3.0 numpy==2.3.4
WORKDIR /work
