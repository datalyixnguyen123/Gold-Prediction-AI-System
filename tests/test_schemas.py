from datetime import datetime, timezone
from decimal import Decimal
import pytest
from pydantic import ValidationError
from goldai.schemas import ObservationCreate

def valid_payload():
    return {
        "source_id": "TEST-01", "provider": "GoldAI test fixture",
        "market": "INTERNATIONAL", "instrument": "XAUUSD",
        "observation_type": "PRICE", "quote_type": "REFERENCE",
        "value": "2650.25", "currency": "USD", "unit": "USD/troy_oz",
        "observation_time": datetime(2026, 12, 14, 3, 0, tzinfo=timezone.utc),
        "retrieved_at": datetime(2026, 12, 14, 3, 1, tzinfo=timezone.utc),
        "source_url": "https://example.invalid/test-fixture",
    }

def test_valid_observation_is_parsed():
    observation = ObservationCreate.model_validate(valid_payload())
    assert observation.instrument == "XAUUSD"
    assert observation.value == Decimal("2650.25")
    assert observation.currency == "USD"

def test_naive_observation_timestamp_is_rejected():
    payload = valid_payload()
    payload["observation_time"] = datetime(2026, 12, 14, 3, 0)
    with pytest.raises(ValidationError):
        ObservationCreate.model_validate(payload)

def test_non_positive_gold_price_is_rejected():
    payload = valid_payload()
    payload["value"] = "0"
    with pytest.raises(ValidationError):
        ObservationCreate.model_validate(payload)

def test_fx_market_requires_fx_rate_type():
    payload = valid_payload()
    payload["market"] = "FX"
    with pytest.raises(ValidationError):
        ObservationCreate.model_validate(payload)

def test_unknown_fields_are_rejected():
    payload = valid_payload()
    payload["made_up_field"] = "not allowed"
    with pytest.raises(ValidationError):
        ObservationCreate.model_validate(payload)
