FROM python:3.11.9-slim AS base

WORKDIR /app

RUN groupadd --gid 1000 pipeline && \
    useradd --uid 1000 --gid pipeline --shell /bin/bash --create-home pipeline

COPY pyproject.toml VERSION ./

# Install only declared runtime dependencies (structlog, datadog, etc.)
# without the package itself, since src/ is not yet available.
RUN pip install --no-cache-dir structlog "datadog>=0.47,<1"

FROM base AS production

COPY src/ src/
RUN pip install --no-cache-dir --no-deps .

USER pipeline

ENTRYPOINT ["python", "-m", "gm_compute360"]
