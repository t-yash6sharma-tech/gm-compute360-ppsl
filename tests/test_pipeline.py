"""Tests for the core pipeline logic."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from gm_compute360.config import PipelineConfig
from gm_compute360.pipeline import MerchantMetric, Pipeline, Transaction, _coerce_date


@pytest.fixture()
def config(monkeypatch: pytest.MonkeyPatch) -> PipelineConfig:
    """Build a test config without hitting real env vars."""
    monkeypatch.setenv("PIPELINE_START_DATE", "2026-03-01")
    monkeypatch.setenv("PIPELINE_END_DATE", "2026-03-01")
    monkeypatch.setenv("DRY_RUN", "true")
    return PipelineConfig.from_env()


@pytest.fixture()
def pipeline(config: PipelineConfig) -> Pipeline:
    return Pipeline(config)


class TestCoerceDate:
    def test_date_passthrough(self) -> None:
        d = date(2026, 1, 1)
        assert _coerce_date(d) is d

    def test_string_coercion(self) -> None:
        assert _coerce_date("2026-03-12") == date(2026, 3, 12)

    def test_invalid_raises(self) -> None:
        with pytest.raises(ValueError):
            _coerce_date("bad")


class TestTransform:
    def test_valid_records(self, pipeline: Pipeline) -> None:
        raw = [
            {
                "merchant_id": " M001 ",
                "txn_id": "T1",
                "txn_date": "2026-03-01",
                "txn_amount": "100.50",
                "product_code": "upi",
                "status": "success",
            },
        ]
        result = pipeline.transform(raw)
        assert len(result) == 1
        assert result[0].merchant_id == "M001"
        assert result[0].product_code == "UPI"
        assert result[0].status == "SUCCESS"
        assert result[0].txn_amount == Decimal("100.50")

    def test_malformed_records_skipped(self, pipeline: Pipeline) -> None:
        raw = [{"merchant_id": "M001"}]  # missing fields
        result = pipeline.transform(raw)
        assert len(result) == 0

    def test_empty_input(self, pipeline: Pipeline) -> None:
        assert pipeline.transform([]) == []


class TestAggregate:
    def test_single_merchant(self, pipeline: Pipeline) -> None:
        txns = [
            Transaction("M1", "T1", date(2026, 3, 1), Decimal("100"), "UPI", "SUCCESS"),
            Transaction("M1", "T2", date(2026, 3, 1), Decimal("200"), "UPI", "FAILURE"),
            Transaction("M1", "T3", date(2026, 3, 1), Decimal("300"), "UPI", "SUCCESS"),
        ]
        result = pipeline.aggregate(txns)
        assert len(result) == 1

        m = result[0]
        assert m.merchant_id == "M1"
        assert m.txn_count == 3
        assert m.txn_success_count == 2
        assert m.txn_failure_count == 1
        assert m.gross_merchandise_value == Decimal("600")
        assert m.net_merchandise_value == Decimal("400")

    def test_multiple_products(self, pipeline: Pipeline) -> None:
        txns = [
            Transaction("M1", "T1", date(2026, 3, 1), Decimal("100"), "UPI", "SUCCESS"),
            Transaction("M1", "T2", date(2026, 3, 1), Decimal("200"), "EDC", "SUCCESS"),
        ]
        result = pipeline.aggregate(txns)
        assert len(result) == 2

    def test_empty_input(self, pipeline: Pipeline) -> None:
        assert pipeline.aggregate([]) == []


class TestValidate:
    def test_valid_metrics(self, pipeline: Pipeline) -> None:
        metrics = [
            MerchantMetric(
                "M1",
                date(2026, 3, 1),
                "UPI",
                10,
                8,
                2,
                Decimal("1000"),
                Decimal("800"),
                Decimal("0.8"),
                date.today(),
                "0.1.0",
            ),
        ]
        pipeline.validate(metrics)  # should not raise

    def test_negative_txn_count_raises(self, pipeline: Pipeline) -> None:
        metrics = [
            MerchantMetric(
                "M1",
                date(2026, 3, 1),
                "UPI",
                -1,
                0,
                0,
                Decimal("0"),
                Decimal("0"),
                Decimal("0"),
                date.today(),
                "0.1.0",
            ),
        ]
        with pytest.raises(ValueError, match="Negative txn_count"):
            pipeline.validate(metrics)

    def test_nmv_exceeds_gmv_raises(self, pipeline: Pipeline) -> None:
        metrics = [
            MerchantMetric(
                "M1",
                date(2026, 3, 1),
                "UPI",
                1,
                1,
                0,
                Decimal("100"),
                Decimal("200"),
                Decimal("1"),
                date.today(),
                "0.1.0",
            ),
        ]
        with pytest.raises(ValueError, match="NMV exceeds GMV"):
            pipeline.validate(metrics)


class TestPipelineRun:
    def test_dry_run_returns_empty(self, pipeline: Pipeline) -> None:
        result = pipeline.run()
        assert result == []

    def test_ingest_returns_empty(self, pipeline: Pipeline) -> None:
        assert pipeline.ingest() == []
