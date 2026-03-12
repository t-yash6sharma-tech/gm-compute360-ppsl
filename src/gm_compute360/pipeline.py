"""Core pipeline runner for GM Compute360.

Orchestrates the five-stage pipeline: ingest, transform, aggregate, validate, write.
Each stage is independently testable and logs structured output.

Usage:
    from gm_compute360.config import PipelineConfig
    from gm_compute360.pipeline import Pipeline

    config = PipelineConfig.from_env()
    pipeline = Pipeline(config)
    pipeline.run()
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any

from gm_compute360.config import PipelineConfig
from gm_compute360.observability import MetricsCollector, get_logger

logger = get_logger(__name__)


@dataclass
class Transaction:
    """A single merchant transaction record."""

    merchant_id: str
    txn_id: str
    txn_date: date
    txn_amount: Decimal
    product_code: str
    status: str


@dataclass
class MerchantMetric:
    """Aggregated daily metric for a merchant/product combination."""

    merchant_id: str
    metric_date: date
    product_code: str
    txn_count: int
    txn_success_count: int
    txn_failure_count: int
    gross_merchandise_value: Decimal
    net_merchandise_value: Decimal
    success_rate: Decimal
    pipeline_run_date: date
    pipeline_version: str


class Pipeline:
    """Five-stage pipeline: ingest -> transform -> aggregate -> validate -> write."""

    def __init__(self, config: PipelineConfig) -> None:
        self.config = config
        self.metrics = MetricsCollector.from_env(prefix="gm_compute360.pipeline")

    def run(self) -> list[MerchantMetric]:
        """Execute the full pipeline and return computed metrics."""
        logger.info(
            "Pipeline starting",
            extra={
                "job_name": "gm_compute360",
                "target_date": f"{self.config.start_date}/{self.config.end_date}",
            },
        )

        raw = self.ingest()
        cleaned = self.transform(raw)
        aggregated = self.aggregate(cleaned)
        self.validate(aggregated)

        if not self.config.dry_run:
            self.write(aggregated)

        self.metrics.flush()
        logger.info("Pipeline completed", extra={"record_count": len(aggregated)})
        return aggregated

    def ingest(self) -> list[dict[str, Any]]:
        """Stage 1: Read raw transaction data for the configured date range.

        Returns raw dicts — the actual data-source integration is intentionally
        a thin boundary that will be swapped in when the data store is connected.
        """
        logger.info("Ingest: reading data for %s to %s", self.config.start_date, self.config.end_date)
        return []

    def transform(self, raw: list[dict[str, Any]]) -> list[Transaction]:
        """Stage 2: Clean, normalise, and type raw records into Transaction objects."""
        transactions: list[Transaction] = []
        skipped = 0

        for record in raw:
            try:
                txn = Transaction(
                    merchant_id=str(record["merchant_id"]).strip(),
                    txn_id=str(record["txn_id"]).strip(),
                    txn_date=_coerce_date(record["txn_date"]),
                    txn_amount=Decimal(str(record["txn_amount"])),
                    product_code=str(record["product_code"]).strip().upper(),
                    status=str(record["status"]).strip().upper(),
                )
                transactions.append(txn)
            except (KeyError, ValueError, ArithmeticError) as exc:
                skipped += 1
                logger.warning("Skipped malformed record: %s", exc)

        self.metrics.increment("rows_ingested", len(transactions))
        self.metrics.increment("rows_skipped", skipped)
        return transactions

    def aggregate(self, transactions: list[Transaction]) -> list[MerchantMetric]:
        """Stage 3: Aggregate transactions into daily merchant/product metrics."""
        from collections import defaultdict
        from datetime import date as _date

        buckets: dict[tuple[str, _date, str], list[Transaction]] = defaultdict(list)
        for txn in transactions:
            buckets[(txn.merchant_id, txn.txn_date, txn.product_code)].append(txn)

        today = date.today()
        results: list[MerchantMetric] = []

        for (mid, txn_date, pcode), txns in buckets.items():
            total = len(txns)
            success = sum(1 for t in txns if t.status == "SUCCESS")
            failure = sum(1 for t in txns if t.status == "FAILURE")
            gmv = sum((t.txn_amount for t in txns), Decimal(0))
            nmv = sum((t.txn_amount for t in txns if t.status == "SUCCESS"), Decimal(0))
            rate = Decimal(success) / Decimal(total) if total else Decimal(0)

            results.append(
                MerchantMetric(
                    merchant_id=mid,
                    metric_date=txn_date,
                    product_code=pcode,
                    txn_count=total,
                    txn_success_count=success,
                    txn_failure_count=failure,
                    gross_merchandise_value=gmv,
                    net_merchandise_value=nmv,
                    success_rate=rate,
                    pipeline_run_date=today,
                    pipeline_version=self.config.pipeline_version,
                )
            )

        self.metrics.increment("metrics_produced", len(results))
        return results

    def validate(self, metrics: list[MerchantMetric]) -> None:
        """Stage 4: Quality checks on aggregated output.

        Raises ValueError if any critical check fails.
        """
        for m in metrics:
            if m.txn_count < 0:
                raise ValueError(f"Negative txn_count for merchant {m.merchant_id}")
            if m.success_rate < 0 or m.success_rate > 1:
                raise ValueError(f"Success rate out of [0,1] for merchant {m.merchant_id}")
            if m.net_merchandise_value > m.gross_merchandise_value:
                raise ValueError(f"NMV exceeds GMV for merchant {m.merchant_id}")

        logger.info("Validation passed", extra={"record_count": len(metrics)})

    def write(self, metrics: list[MerchantMetric]) -> None:
        """Stage 5: Write validated metrics to the output path.

        Actual file/table writing will be implemented when the output
        store is configured. Currently logs what would be written.
        """
        logger.info(
            "Write: %d records to %s",
            len(metrics),
            self.config.output_path,
            extra={"output_path": self.config.output_path, "record_count": len(metrics)},
        )


def _coerce_date(value: Any) -> date:
    """Coerce a value to a date. Accepts date objects or YYYY-MM-DD strings."""
    if isinstance(value, date):
        return value
    from datetime import datetime

    return datetime.strptime(str(value), "%Y-%m-%d").date()
