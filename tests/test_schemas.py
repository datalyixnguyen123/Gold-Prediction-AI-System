
from datetime import datetime, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from goldai.schemas import (
    MAX_RAW_PAYLOAD_BYTES,
    DataSourceCreate,
    DataSourceReview,
    ExceptionCreate,
    ForecastCreate,
    ForecastTargetCode,
    ObservationCreate,
    SnapshotCreate,
    SourceStatus,
)


def valid_observation_payload():
    return {
        "source_id": "TEST-01",
        "provider": "GoldAI test fixture",
        "market": "INTERNATIONAL",
        "instrument": "XAUUSD",
        "observation_type": "PRICE",
        "quote_type": "REFERENCE",
        "value": "2650.25",
        "currency": "USD",
        "unit": "USD/troy_oz",
        "observation_time": datetime(2026, 12, 14, 3, 0, tzinfo=timezone.utc),
        "retrieved_at": datetime(2026, 12, 14, 3, 1, tzinfo=timezone.utc),
        "source_url": "https://example.invalid/test-fixture",
    }


def valid_source_payload():
    return {
        "source_id": "TEST-FEED-01",
        "provider": "Example Provider",
        "source_name": "Example market feed",
        "base_url": "https://example.invalid/api",
        "markets": ["INTERNATIONAL", "FX"],
        "description": "Synthetic source used only in tests",
    }


def test_valid_observation_is_parsed():
    observation = ObservationCreate.model_validate(valid_observation_payload())
    assert observation.instrument == "XAUUSD"
    assert observation.value == Decimal("2650.25")
    assert observation.currency == "USD"


def test_naive_observation_timestamp_is_rejected():
    payload = valid_observation_payload()
    payload["observation_time"] = datetime(2026, 12, 14, 3, 0)
    with pytest.raises(ValidationError):
        ObservationCreate.model_validate(payload)


def test_non_positive_gold_price_is_rejected():
    payload = valid_observation_payload()
    payload["value"] = "0"
    with pytest.raises(ValidationError):
        ObservationCreate.model_validate(payload)


def test_fx_market_requires_fx_rate_type():
    payload = valid_observation_payload()
    payload["market"] = "FX"
    with pytest.raises(ValidationError):
        ObservationCreate.model_validate(payload)


def test_unknown_observation_fields_are_rejected():
    payload = valid_observation_payload()
    payload["made_up_field"] = "not allowed"
    with pytest.raises(ValidationError):
        ObservationCreate.model_validate(payload)


def test_observation_currency_is_normalized_and_validated():
    payload = valid_observation_payload()
    payload["currency"] = "usd"
    observation = ObservationCreate.model_validate(payload)
    assert observation.currency == "USD"

    payload["currency"] = "12A"
    with pytest.raises(ValidationError):
        ObservationCreate.model_validate(payload)


def test_observation_rejects_non_finite_value():
    for bad_value in ("NaN", "Infinity", "-Infinity"):
        payload = valid_observation_payload()
        payload["value"] = bad_value
        with pytest.raises(ValidationError):
            ObservationCreate.model_validate(payload)


def test_observation_rejects_oversized_raw_payload():
    payload = valid_observation_payload()
    payload["raw_payload"] = {"blob": "a" * (MAX_RAW_PAYLOAD_BYTES + 1)}
    with pytest.raises(ValidationError):
        ObservationCreate.model_validate(payload)


def test_source_registration_rejects_duplicate_market_scope():
    payload = valid_source_payload()
    payload["markets"] = ["FX", "FX"]
    with pytest.raises(ValidationError):
        DataSourceCreate.model_validate(payload)


def test_source_approval_requires_terms_and_ingestion_permission():
    with pytest.raises(ValidationError):
        DataSourceReview.model_validate({"status": "APPROVED", "ingestion_allowed": True})

    payload = {
        "status": "APPROVED",
        "terms_reference": "https://example.invalid/terms",
        "terms_reviewed_at": datetime(2026, 12, 14, 3, 0, tzinfo=timezone.utc),
        "ingestion_allowed": False,
        "rationale": "Terms reviewed but ingestion not approved",
    }
    with pytest.raises(ValidationError):
        DataSourceReview.model_validate(payload)


def test_source_can_be_approved_with_explicit_rights_review():
    review = DataSourceReview.model_validate(
        {
            "status": SourceStatus.APPROVED,
            "terms_reference": "https://example.invalid/terms",
            "terms_reviewed_at": datetime(2026, 12, 14, 3, 0, tzinfo=timezone.utc),
            "ingestion_allowed": True,
            "analytics_allowed": True,
            "model_training_allowed": False,
            "redistribution_allowed": False,
            "rationale": "Terms reviewed and ingestion rights approved",
        }
    )
    assert review.status == SourceStatus.APPROVED
    assert review.analytics_allowed is True
    assert review.model_training_allowed is False


def test_snapshot_cutoff_cannot_be_after_snapshot_time():
    SnapshotCreate.model_validate(
        {
            "snapshot_time": datetime(2026, 12, 14, 3, 0, tzinfo=timezone.utc),
            "cutoff_time": datetime(2026, 12, 14, 2, 59, tzinfo=timezone.utc),
        }
    )
    with pytest.raises(ValidationError):
        SnapshotCreate.model_validate(
            {
                "snapshot_time": datetime(2026, 12, 14, 3, 0, tzinfo=timezone.utc),
                "cutoff_time": datetime(2026, 12, 14, 3, 1, tzinfo=timezone.utc),
            }
        )


def test_buy_and_sell_are_distinct_forecast_targets():
    base = {
        "snapshot_id": "00000000-0000-0000-0000-000000000001",
        "provider": "SJC",
        "market": "DOMESTIC",
        "instrument": "SJC_GOLD_BAR",
        "currency": "VND",
        "unit": "VND/tael",
        "horizon_days": 7,
        "model_name": "baseline-naive",
        "model_version": "0.1.0",
        "point_forecast": "82000000",
    }
    buy = ForecastCreate.model_validate(
        {**base, "target_code": ForecastTargetCode.SJC_GOLD_BAR_BUY, "quote_type": "BUY"}
    )
    sell = ForecastCreate.model_validate(
        {**base, "target_code": ForecastTargetCode.SJC_GOLD_BAR_SELL, "quote_type": "SELL"}
    )
    assert buy.target_code != sell.target_code
    assert buy.quote_type.value == "BUY"
    assert sell.quote_type.value == "SELL"


def test_buy_target_cannot_be_submitted_as_sell_quote():
    base = {
        "snapshot_id": "00000000-0000-0000-0000-000000000001",
        "target_code": "SJC_GOLD_BAR_BUY",
        "provider": "SJC",
        "market": "DOMESTIC",
        "instrument": "SJC_GOLD_BAR",
        "quote_type": "SELL",
        "currency": "VND",
        "unit": "VND/tael",
        "horizon_days": 7,
        "model_name": "baseline-naive",
        "model_version": "0.1.0",
        "point_forecast": "82000000",
    }
    with pytest.raises(ValidationError):
        ForecastCreate.model_validate(base)


def test_forecast_horizon_only_accepts_seven_or_thirty_calendar_days():
    base = {
        "snapshot_id": "00000000-0000-0000-0000-000000000001",
        "target_code": "XAU_USD_REFERENCE",
        "provider": "reference-provider",
        "market": "INTERNATIONAL",
        "instrument": "XAUUSD",
        "quote_type": "REFERENCE",
        "currency": "USD",
        "unit": "USD/troy_oz",
        "model_name": "baseline-naive",
        "model_version": "0.1.0",
        "point_forecast": "2650",
    }
    for days in (7, 30):
        ForecastCreate.model_validate({**base, "horizon_days": days})
    with pytest.raises(ValidationError):
        ForecastCreate.model_validate({**base, "horizon_days": 14})


def test_forecast_quantile_crossing_is_rejected():
    base = {
        "snapshot_id": "00000000-0000-0000-0000-000000000001",
        "target_code": "XAU_USD_REFERENCE",
        "provider": "reference-provider",
        "market": "INTERNATIONAL",
        "instrument": "XAUUSD",
        "quote_type": "REFERENCE",
        "currency": "USD",
        "unit": "USD/troy_oz",
        "horizon_days": 7,
        "model_name": "baseline-naive",
        "model_version": "0.1.0",
        "point_forecast": "2650",
        "lower_quantile": "2700",
        "upper_quantile": "2600",
    }
    with pytest.raises(ValidationError):
        ForecastCreate.model_validate(base)


def test_forecast_point_must_lie_within_quantiles():
    base = {
        "snapshot_id": "00000000-0000-0000-0000-000000000001",
        "target_code": "XAU_USD_REFERENCE",
        "provider": "reference-provider",
        "market": "INTERNATIONAL",
        "instrument": "XAUUSD",
        "quote_type": "REFERENCE",
        "currency": "USD",
        "unit": "USD/troy_oz",
        "horizon_days": 7,
        "model_name": "baseline-naive",
        "model_version": "0.1.0",
        "point_forecast": "2650",
        "lower_quantile": "2660",
        "upper_quantile": "2700",
    }
    with pytest.raises(ValidationError):
        ForecastCreate.model_validate(base)

    base.update({"point_forecast": "2710", "lower_quantile": "2600", "upper_quantile": "2700"})
    with pytest.raises(ValidationError):
        ForecastCreate.model_validate(base)


def test_exception_scope_validates_source_id_pattern():
    global_exc = ExceptionCreate.model_validate(
        {"scope": " all_observations ", "rationale": "Solo review window enabled for bootstrap"}
    )
    assert global_exc.scope == "ALL_OBSERVATIONS"

    source_exc = ExceptionCreate.model_validate(
        {"scope": "source:test-feed_01", "rationale": "Single source exception approved"}
    )
    assert source_exc.scope == "SOURCE:TEST-FEED_01"

    for bad_scope in ("GLOBAL", "SOURCE:A", "SOURCE:-BAD", "SOURCE:BAD ID", "SOURCE:" + "X" * 41):
        with pytest.raises(ValidationError):
            ExceptionCreate.model_validate(
                {"scope": bad_scope, "rationale": "Invalid scope test rationale"}
            )