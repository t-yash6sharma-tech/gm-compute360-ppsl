# vision

## purpose

`gm-compute360-ppsl` is a Python pipeline service that computes 360-degree Gross Merchandise (GM) metrics for merchants in Paytm's ecosystem. It aggregates transaction data, derives financial and performance signals, and produces structured output datasets consumed by downstream reporting, ML scoring, and analytics systems. It is owned by the DWH team and is part of the MAP (Merchant Analytics Platform) suite.

## principles

- **correctness over speed** — metric outputs must be reproducible and auditable; we prefer slow and right over fast and wrong
- **pipeline-first** — every computation is a discrete, testable pipeline stage, not a monolithic script
- **observable by default** — all pipeline runs emit structured logs with execution metadata so failures are traceable without manual investigation
- **idempotent by design** — re-running a pipeline for the same input date/window produces identical output; no side-effect accumulation
- **explicit over implicit** — configuration, environment variables, and data contracts are declared explicitly; magic defaults are avoided

## milestones

| # | milestone | status | description |
|---|-----------|--------|-------------|
| 1 | Foundry scaffolding | done | Repo initialised with foundry config, CI/CD, linting, and tooling |
| 2 | Core pipeline | not started | Implement source ingestion, transformation, and GM metric computation |
| 3 | Test coverage ≥ 80% | not started | Add unit and integration tests covering all pipeline stages |
| 4 | First production run | not started | Deploy to staging, validate output schema, promote to production |
| 5 | Downstream integration | not started | Connect output datasets to MAP reporting and ML scoring pipelines |

### tech debt

Identified during `foundry init`. Structural improvements that don't add features but improve codebase health.

| # | item | severity | description |
|---|------|----------|-------------|
| 1 | no source code | critical | Repo contains only scaffolding; application code has not been written yet |
| 2 | no tests | high | No test files or test framework usage present |
| 3 | no CI test execution | high | CI pipeline exists but has no source to run against |
| 4 | no linting targets | medium | Makefile lint target points to `src/` and `tests/` which are empty |
| 5 | VERSION placeholder | low | VERSION = 0.1.0 but no tagged release exists yet |

severity: `critical`, `high`, `medium`, `low`

## non-goals

- This service does not build a custom authentication system — it relies on environment-level credentials and Paytm internal SSO where applicable.
- This service does not serve a user-facing API or UI — it is a batch pipeline producing datasets.
- This service does not own the source transaction data — it reads from upstream MAP/DWH data stores.
- This service does not manage downstream consumption — reports, dashboards, and ML models are the responsibility of their respective owners.

## tech stack

| layer | technology |
|-------|-----------|
| language | Python 3.11 |
| framework | — (plain Python pipeline; no web framework) |
| build tool | setuptools + pip |
| linter / formatter | ruff |
| test framework | pytest + pytest-cov |
| ci/cd | Bitbucket Pipelines |
| version control | Bitbucket (`paytmteam/gm-compute360-ppsl`) |
