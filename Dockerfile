FROM python:3.11.9-slim AS base

WORKDIR /app

RUN groupadd --gid 1000 pipeline && \
    useradd --uid 1000 --gid pipeline --shell /bin/bash --create-home pipeline

COPY pyproject.toml VERSION ./
RUN pip install --no-cache-dir .

FROM base AS production

COPY src/ src/

USER pipeline

ENTRYPOINT ["python", "-m", "gm_compute360"]
