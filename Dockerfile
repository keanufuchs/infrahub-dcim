# This Dockerfile serves two purposes:
# 1. It builds a custom Infrahub image with the `app` python module included. It can now be imported and used within the Infrahub environment (in generators for example).
# 2. It builds a container that runs streamlit to serve the data viewer web application.
ARG INFRAHUB_BASE_VERSION=1.4.3
FROM registry.opsmill.io/opsmill/infrahub:${INFRAHUB_BASE_VERSION}

WORKDIR /opt/local
COPY pyproject.toml README.md ./
COPY app/ app/

# Install uv and use it to install dependencies
RUN pip install --no-cache-dir uv && \
    uv pip install --system .

WORKDIR /source
