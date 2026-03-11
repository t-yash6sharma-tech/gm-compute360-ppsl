# Data Dictionary

This document describes the input and output data schemas for the `gm-compute360-ppsl` pipeline.

> **Status:** Placeholder — schemas will be filled in as source code is implemented.
> Column definitions, types, and business rules should be updated alongside each pipeline stage.

---

## Input Datasets

### Transaction Data

| column | type | description | nullable |
|--------|------|-------------|----------|
| `merchant_id` | `string` | Unique identifier for the merchant | No |
| `txn_id` | `string` | Unique transaction identifier | No |
| `txn_date` | `date` | Date of the transaction (`YYYY-MM-DD`) | No |
| `txn_amount` | `decimal(18,2)` | Transaction amount in INR | No |
| `product_code` | `string` | Product/instrument code (e.g., UPI, EDC, PG) | No |
| `status` | `string` | Transaction status (`SUCCESS`, `FAILURE`, `PENDING`) | No |
| `_ingested_at` | `timestamp` | Ingestion timestamp (pipeline metadata) | No |

### Merchant Master Data

| column | type | description | nullable |
|--------|------|-------------|----------|
| `merchant_id` | `string` | Unique merchant identifier (join key) | No |
| `merchant_name` | `string` | Merchant display name | Yes |
| `category` | `string` | Merchant category code (MCC) | Yes |
| `onboarding_date` | `date` | Date merchant was onboarded | Yes |
| `status` | `string` | Merchant status (`ACTIVE`, `INACTIVE`, `SUSPENDED`) | No |

---

## Output Datasets

### GM Metrics — Merchant Daily

Primary output table: daily GM metrics per merchant.

| column | type | description | nullable |
|--------|------|-------------|----------|
| `merchant_id` | `string` | Merchant identifier | No |
| `metric_date` | `date` | Date the metric applies to | No |
| `product_code` | `string` | Product/instrument code | No |
| `txn_count` | `int` | Total number of transactions | No |
| `txn_success_count` | `int` | Number of successful transactions | No |
| `txn_failure_count` | `int` | Number of failed transactions | No |
| `gross_merchandise_value` | `decimal(18,2)` | Total GMV across all transactions | No |
| `net_merchandise_value` | `decimal(18,2)` | GMV of successful transactions only | No |
| `success_rate` | `decimal(5,4)` | `txn_success_count / txn_count` | No |
| `pipeline_run_date` | `date` | Date this record was computed | No |
| `pipeline_version` | `string` | Version of the pipeline that produced this record | No |

**Partitioning:** by `metric_date`

**Primary key:** `(merchant_id, metric_date, product_code)`

**Idempotency:** Reprocessing the same `metric_date` overwrites the partition entirely.

---

## Business Rules & Definitions

| term | definition |
|------|-----------|
| **GMV (Gross Merchandise Value)** | Sum of `txn_amount` for all transactions regardless of status |
| **NMV (Net Merchandise Value)** | Sum of `txn_amount` for `status = 'SUCCESS'` transactions only |
| **Success Rate** | `successful_txns / total_txns` for the period; `NULL` if `total_txns = 0` |
| **Execution Date Window** | The date range for which the pipeline computes metrics, set via `PIPELINE_START_DATE` / `PIPELINE_END_DATE` |

---

## Lineage

```
Transaction Data  ──┐
                    ├──▶ Transform ──▶ Aggregate ──▶ Validate ──▶ GM Metrics Daily
Merchant Master   ──┘
```

Full lineage diagram to be updated as pipeline stages are implemented. See [pipeline-architecture.md](pipeline-architecture.md) for the stage descriptions.

---

## Schema Change Policy

- Any change to output column names, types, or removal of columns is a **breaking change** and requires a new output table version.
- Adding nullable columns to the output is a **non-breaking change**.
- All schema changes must be reflected in this file and reviewed in the PR that introduces the change.
