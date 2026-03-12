# Pipeline Architecture

## Overview

`gm-compute360-ppsl` is a batch data pipeline that computes 360-degree Gross Merchandise (GM) metrics for merchants in Paytm's ecosystem. It reads from upstream MAP/DWH data stores, applies transformations and aggregations, and writes structured output datasets consumed by reporting, ML scoring, and analytics systems.

```
┌─────────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐
│   Upstream Sources  │────▶│   GM Compute360       │────▶│  Downstream Systems │
│                     │     │   Pipeline            │     │                     │
│ - Transaction data  │     │                       │     │ - Reporting / BI    │
│ - Merchant data     │     │  1. Ingest            │     │ - ML scoring        │
│ - Product/EDC data  │     │  2. Transform         │     │ - Analytics         │
│ - MAP feature store │     │  3. Aggregate         │     │ - MAP feature store │
└─────────────────────┘     │  4. Validate          │     └─────────────────────┘
                            │  5. Write output      │
                            └──────────────────────┘
```

## Pipeline Stages

### 1. Ingest
Reads raw input data from upstream DWH tables or MAP data stores for the configured execution date window.

- Input: configurable date range via environment variables (`PIPELINE_START_DATE`, `PIPELINE_END_DATE`)
- Sources: `Pipeline.ingest()` in `src/gm_compute360/pipeline.py`
- Validation: schema checks on raw input; pipeline fails fast if expected columns are missing

### 2. Transform
Applies business logic to raw data — cleans nulls, normalises merchant IDs, maps product codes to uppercase, and derives intermediate signals.

- Each transformation is a pure function with no side effects
- Transformations are individually testable
- Malformed records are skipped with a structured warning log
- Implementation: `Pipeline.transform()` in `src/gm_compute360/pipeline.py`

### 3. Aggregate
Computes GM metrics across merchant/product/date dimensions. Aggregations are idempotent — running the same date window twice produces identical output.

- Groups by `(merchant_id, txn_date, product_code)`
- Computes: `txn_count`, `txn_success_count`, `txn_failure_count`, `gmv`, `nmv`, `success_rate`
- Implementation: `Pipeline.aggregate()` in `src/gm_compute360/pipeline.py`

### 4. Validate
Applies output quality checks before writing:
- Negative transaction count check
- Success rate range validation (0 to 1)
- NMV must not exceed GMV
- Implementation: `Pipeline.validate()` in `src/gm_compute360/pipeline.py`

### 5. Write Output
Writes validated output datasets to the configured output path.

- Output format: defined in `docs/data-dictionary.md`
- Partitioning: by execution date
- Idempotent: overwrites the partition for the execution date
- Implementation: `Pipeline.write()` in `src/gm_compute360/pipeline.py`

## Error Handling

- All pipeline stages use structured JSON logging via `gm_compute360.observability.logging`
- Transient failures can be retried using `gm_compute360.observability.retry.with_retry`
- Errors are captured by `gm_compute360.observability.errors.ErrorReporter` with optional Sentry integration
- Failures at any stage log a structured error and exit non-zero
- The CI/CD pipeline and scheduler interpret a non-zero exit as a failed run
- CI failures trigger Slack notifications via the `atlassian/slack-notify` pipe (configure `SLACK_WEBHOOK_URL` in Bitbucket repository variables)

## Execution

The pipeline is triggered as a scheduled batch job. Configuration is supplied via environment variables (see `.env.example`).

```bash
# Local dry-run
python -m gm_compute360 --dry-run

# Production
PIPELINE_START_DATE=2026-03-01 PIPELINE_END_DATE=2026-03-01 python -m gm_compute360
```

## Configuration

All configuration is supplied via environment variables. See `.env.example` for the full list. The `PipelineConfig` class in `src/gm_compute360/config.py` loads and validates all settings at startup, failing fast with a clear error if required variables are missing.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `PIPELINE_START_DATE` | Yes | — | Start of date range (YYYY-MM-DD) |
| `PIPELINE_END_DATE` | Yes | — | End of date range (YYYY-MM-DD) |
| `APP_ENV` | No | `development` | Environment name |
| `LOG_LEVEL` | No | `INFO` | Logging level |
| `OUTPUT_PATH` | No | `output/` | Output destination path |
| `DRY_RUN` | No | `false` | Skip write stage when true |
| `SENTRY_DSN` | No | — | Sentry DSN for error reporting |

## Data Flow Diagram (detailed)

```
 ┌───────────────┐     ┌──────────────────┐     ┌──────────────────┐
 │  Raw Records  │────▶│    Transform     │────▶│   Transaction    │
 │  (list[dict]) │     │  clean/normalise │     │   (typed objs)   │
 └───────────────┘     └──────────────────┘     └────────┬─────────┘
                                                         │
                                                         ▼
                       ┌──────────────────┐     ┌──────────────────┐
                       │    Validate      │◀────│   Aggregate      │
                       │  quality checks  │     │  group & compute │
                       └────────┬─────────┘     └──────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │     Write        │
                       │  output to path  │
                       └──────────────────┘
```

## Observability

- **Structured logging**: JSON-formatted via `gm_compute360.observability.logging.JsonFormatter`
- **Metrics**: counters/gauges/timers via `gm_compute360.observability.metrics.MetricsCollector`
- **Error reporting**: centralised via `gm_compute360.observability.errors.ErrorReporter`
- **Retry**: exponential backoff via `gm_compute360.observability.retry.with_retry`

## Related Documents

- [Data Dictionary](data-dictionary.md) — input and output schemas, column definitions
- [Instructions for coding agents](instructions.md) — conventions, workflow, key paths
- [CONTRIBUTING.md](../CONTRIBUTING.md) — branching, commit, and PR conventions
- [Vision](./../.foundry/vision.md) — project purpose, principles, milestones
