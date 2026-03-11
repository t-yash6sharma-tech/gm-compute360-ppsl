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
- Sources: defined in `src/` once implemented
- Validation: schema checks on raw input; pipeline fails fast if expected columns are missing

### 2. Transform
Applies business logic to raw data — cleans nulls, normalises merchant IDs, maps product codes, and derives intermediate signals.

- Each transformation is a pure function with no side effects
- Transformations are individually testable

### 3. Aggregate
Computes GM metrics across merchant/product/date dimensions. Aggregations are idempotent — running the same date window twice produces identical output.

### 4. Validate
Applies output quality checks before writing:
- Row count vs. previous run threshold
- Null rate checks on critical metric columns
- Schema conformance against expected output schema

### 5. Write Output
Writes validated output datasets to the configured output path.

- Output format: defined in `docs/data-dictionary.md`
- Partitioning: by execution date
- Idempotent: overwrites the partition for the execution date

## Execution

The pipeline is triggered as a scheduled batch job. Configuration is supplied via environment variables (see `.env.example`).

```bash
# Local dry-run (once source code exists)
python -m gm_compute360 --date 2026-03-01 --dry-run
```

## Error Handling

> To be implemented. See foundry task #11.

- Failures at any stage log a structured error and exit non-zero.
- The CI/CD pipeline and scheduler interpret a non-zero exit as a failed run.
- Retry and alerting strategy to be documented once implemented (see foundry tasks #11, #38).

## Configuration

All configuration is supplied via environment variables. See `.env.example` for the full list. Never hardcode values — read from `os.environ` at startup and fail early if required variables are missing.

## Data Flow Diagram (detailed)

> To be filled in once source code is implemented. Each stage's input/output schema will be documented here alongside the code.

## Related Documents

- [Data Dictionary](data-dictionary.md) — input and output schemas, column definitions
- [Instructions for coding agents](instructions.md) — conventions, workflow, key paths
- [CONTRIBUTING.md](../CONTRIBUTING.md) — branching, commit, and PR conventions
- [Vision](./../.foundry/vision.md) — project purpose, principles, milestones
