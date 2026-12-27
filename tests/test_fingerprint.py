
import pytest

from datetime import datetime, timezone, timedelta
from decimal import Decimal

from goldai.ingestion.fingerprint import (
    canonical_observation,
    compute_content_hash,
)

from goldai.schemas import (
    Market,
    ObservationCreate,
    ObservationType,
    QuoteType,
)


from goldai.ingestion.fingerprint import (
    _normalize_datetime,
    _normalize_decimal,
)

def make_observation(**overrides):
    payload = {
        "source_id": "SJC_SOURCE",
        "provider": "SJC",
        "market": Market.DOMESTIC,
        "instrument": "SJC",
        "observation_type": ObservationType.PRICE,
        "quote_type": QuoteType.BUY,
        "value": Decimal("150000000"),
        "currency": "VND",
        "unit": "VND/tael",
        "observation_time": datetime(2026, 12, 27, 8, 0, tzinfo=timezone.utc),
        "retrieved_at": datetime(2026, 12, 27, 8, 5, tzinfo=timezone.utc),
        "source_url": "https://example.com/gold",
    }
    payload.update(overrides)

    return ObservationCreate.model_validate(payload)


def test_same_observation_has_same_fingerprint():
    first = make_observation()
    second = make_observation()

    assert compute_content_hash(first) == compute_content_hash(second)


def test_decimal_scale_does_not_change_fingerprint():
    first = make_observation(value=Decimal("1000.0"))
    second = make_observation(value=Decimal("1000.00"))

    assert compute_content_hash(first) == compute_content_hash(second)


def test_timezone_offset_does_not_change_fingerprint():
    first = make_observation(observation_time=datetime(2026, 12, 27, 8, 0, tzinfo=timezone.utc))
    second = make_observation(observation_time=datetime(2026, 12, 27, 15, 0, tzinfo=timezone(timedelta(hours=7))))

    assert compute_content_hash(first) == compute_content_hash(second)


def test_retrieved_at_does_not_change_fingerprint():
    first = make_observation(retrieved_at=datetime(2026, 12, 27, 8, 5, tzinfo=timezone.utc))
    second = make_observation(retrieved_at=datetime(2026, 12, 27, 9, 5, tzinfo=timezone.utc))

    assert compute_content_hash(first) == compute_content_hash(second)


def test_raw_payload_does_not_change_fingerprint():
    first = make_observation(raw_payload={"row_number": 2})
    second = make_observation(raw_payload={"row_number": 10})

    assert compute_content_hash(first) == compute_content_hash(second)


def test_source_url_does_not_change_fingerprint():
    first = make_observation(source_url="https://example.com/price-a")
    second = make_observation(source_url="https://example.com/price-b")

    assert compute_content_hash(first) == compute_content_hash(second)


def test_value_change_changes_fingerprint():
    first = make_observation(value=Decimal("150000000"))
    second = make_observation(value=Decimal("151000000"))

    assert compute_content_hash(first) != compute_content_hash(second)


def test_observation_time_change_changes_fingerprint():
    first = make_observation(observation_time=datetime(2026, 12, 27, 8, 0, tzinfo=timezone.utc))
    second = make_observation(observation_time=datetime(2026, 12, 27, 9, 0, tzinfo=timezone.utc))

    assert compute_content_hash(first) != compute_content_hash(second)


def test_canonical_observation_excludes_collection_metadata():
    observation = make_observation()
    canonical = canonical_observation(observation)

    assert "retrieved_at" not in canonical
    assert "first_seen_time" not in canonical
    assert "available_at" not in canonical
    assert "source_url" not in canonical
    assert "raw_payload" not in canonical


def test_non_finite_decimal_is_rejected():
    with pytest.raises(ValueError, match="must be finite"):
        _normalize_decimal(Decimal("NaN"))

    with pytest.raises(ValueError, match="must be finite"):
        _normalize_decimal(Decimal("Infinity"))


def test_naive_datetime_is_rejected():
    naive = datetime(2026, 12, 27, 8, 0)
    with pytest.raises(ValueError, match="timezone-aware"):
        _normalize_datetime(naive)


def test_null_datetime_is_preserved():
    assert _normalize_datetime(None) is None


def test_identifier_whitespace_is_not_silently_normalized():
    first = make_observation(instrument="SJC_GOLD_BAR")
    second = make_observation(instrument=" SJC_GOLD_BAR ")

    assert compute_content_hash(first) != compute_content_hash(second)


def test_publication_time_change_changes_fingerprint():
    first = make_observation(publication_time=datetime(2026, 12, 27, 8, 0, tzinfo=timezone.utc))
    second = make_observation(publication_time=datetime(2026, 12, 27, 8, 1, tzinfo=timezone.utc))

    assert compute_content_hash(first) != compute_content_hash(second)


def test_revision_time_change_changes_fingerprint():
    first = make_observation(revision_time=datetime(2026, 12, 27, 8, 0, tzinfo=timezone.utc))
    second = make_observation(revision_time=datetime(2026, 12, 27, 8, 1, tzinfo=timezone.utc))

    assert compute_content_hash(first) != compute_content_hash(second)
