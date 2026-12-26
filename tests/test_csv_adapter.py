
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path

import pytest

from goldai.ingestion.ingestion import (
    CsvAdapterConfig,
    CsvAdapterError,
    parse_csv_observations,
)


FIXTURE = Path(__file__).parent / "fixtures" / "synthetic_gold_quotes.csv"

def config(**overrides):
    values = {
        "field_map": {
            "observation_time": "observed_at",
            "quote_type": "quote",
            "value": "price",
        },
        "static_fields": {
            "source_id": "SYNTHETIC-TEST",
            "provider": "Synthetic Test Provider",
            "market": "DOMESTIC",
            "instrument": "SJC_GOLD_BAR",
            "observation_type": "PRICE",
            "currency": "VND",
            "unit": "VND/tael",
            "retrieved_at": "2026-01-06T09:05:00+07:00",
            "source_url": "https://example.invalid/synthetic-fixture",
        },
    }
    values.update(overrides)
    return CsvAdapterConfig(**values)


def test_parses_synthetic_fixture_into_observations():
    with FIXTURE.open(encoding="utf-8-sig", newline="") as csv_file:
        result = parse_csv_observations(csv_file, config())

    assert result.rows_read == 3
    assert len(result.observations) == 3
    assert not result.issues
    assert result.observations[0].source_id == "SYNTHETIC-TEST"
    assert str(result.observations[0].value) == "82000000"
    assert result.observations[0].quote_type.value == "BUY"
    assert result.observations[1].quote_type.value == "SELL"
    assert result.observations[0].retrieved_at == datetime(2026, 1, 6, 2, 5, tzinfo=timezone.utc)
    assert result.observations[0].raw_payload["ingestion_format"] == "csv"
    assert result.observations[0].raw_payload["row_number"] == 2


def test_reports_invalid_rows_without_discarding_valid_rows():
    csv_text = (
        "observed_at,quote,price\n"
        "2026-01-05T09:00:00+07:00,BUY,82000000\n"
        "not-a-date,SELL,83000000\n"
        "2026-01-06T09:00:00+07:00,BUY,not-a-number\n"
    )

    result = parse_csv_observations(StringIO(csv_text), config())
    assert result.rows_read == 3
    assert len(result.observations) == 1
    assert [issue.row_number for issue in result.issues] == [3, 4]
    assert all(issue.code == "VALIDATION_ERROR" for issue in result.issues)


def test_strips_whitespace_in_field_map_headers():
    cfg = config(
        field_map={
            "observation_time": "  observed_at  ",
            "quote_type": " quote ",
            "value": "price ",
        }
    )
    csv_text = (
        "observed_at,quote,price\n"
        "2026-01-05T09:00:00+07:00,BUY,82000000\n"
    )
    result = parse_csv_observations(StringIO(csv_text), cfg)
    assert len(result.observations) == 1
    assert not result.issues


def test_rejects_missing_mapped_header():
    with pytest.raises(CsvAdapterError, match="missing mapped column"):
        parse_csv_observations(
            StringIO("observed_at,price\n2026-01-05T09:00:00Z,82000000\n"),
            config(),
        )


def test_rejects_duplicate_headers():
    with pytest.raises(CsvAdapterError, match="duplicate column"):
        parse_csv_observations(
            StringIO("observed_at,quote,price,price\n2026-01-05T09:00:00Z,BUY,82000000,82000000\n"),
            config(),
        )


def test_rejects_extra_values_in_a_row():
    result = parse_csv_observations(
        StringIO(
            "observed_at,quote,price\n"
            "2026-01-05T09:00:00Z,BUY,82000000,unexpected\n"
        ),
        config(),
    )

    assert not result.observations
    assert result.issues[0].code == "EXTRA_COLUMNS"
    assert result.issues[0].row_number == 2


def test_enforces_maximum_row_count():
    csv_text = (
        "observed_at,quote,price\n"
        "2026-01-05T09:00:00Z,BUY,82000000\n"
        "2026-01-06T09:00:00Z,BUY,82100000\n"
    )
    with pytest.raises(CsvAdapterError, match="configured limit"):
        parse_csv_observations(StringIO(csv_text), config(max_rows=1))


def test_config_requires_all_ingestion_fields():
    values = {
        "field_map": {"observation_time": "observed_at", "quote_type": "quote", "value": "price"},
        "static_fields": {"source_id": "SYNTHETIC-TEST"},
    }
    with pytest.raises(ValueError, match="required observation field"):
        CsvAdapterConfig(**values)


def test_config_requires_explicit_retrieved_at():
    base = config()
    static_without_retrieved_at = {
        key: value for key, value in base.static_fields.items() if key != "retrieved_at"
    }
    with pytest.raises(ValueError, match="retrieved_at"):
        CsvAdapterConfig(field_map=base.field_map, static_fields=static_without_retrieved_at,)


def test_config_rejects_reserved_raw_payload_field():
    base = config()
    with pytest.raises(ValueError, match="reserved adapter field"):
        CsvAdapterConfig(
            field_map={**base.field_map, "raw_payload": "raw"},
            static_fields=base.static_fields,
        )
    with pytest.raises(ValueError, match="reserved adapter field"):
        CsvAdapterConfig(
            field_map=base.field_map,
            static_fields={**base.static_fields, "raw_payload": {"custom": True}},
        )


def test_config_rejects_unknown_or_conflicting_fields():
    base = config()
    with pytest.raises(ValueError, match="unknown ObservationCreate"):
        CsvAdapterConfig(
            field_map={**base.field_map, "not_a_field": "extra"},
            static_fields=base.static_fields,
        )
    with pytest.raises(ValueError, match="both 'field_map' and 'static_fields'"):
        CsvAdapterConfig(
            field_map={**base.field_map, "source_id": "source"},
            static_fields=base.static_fields,
        )


def test_config_mappings_are_immutable():
    raw_field_map = {
        "observation_time": "observed_at",
        "quote_type": "quote",
        "value": "price",
    }
    raw_static_fields = {
        "source_id": "SYNTHETIC-TEST",
        "provider": "Synthetic Test Provider",
        "market": "DOMESTIC",
        "instrument": "SJC_GOLD_BAR",
        "observation_type": "PRICE",
        "currency": "VND",
        "unit": "VND/tael",
        "retrieved_at": "2026-01-06T09:05:00+07:00",
        "source_url": "https://example.invalid/synthetic-fixture",
    }

    cfg = CsvAdapterConfig(field_map=raw_field_map, static_fields=raw_static_fields)
    raw_field_map["value"] = "mutated"
    raw_static_fields["unit"] = "mutated"
    
    assert cfg.field_map["value"] == "price"
    assert cfg.static_fields["unit"] == "VND/tael"

    with pytest.raises(TypeError):
        cfg.field_map["value"] = "other"  # type: ignore[index]
    with pytest.raises(TypeError):
        cfg.static_fields["unit"] = "other"  # type: ignore[index]


def test_allows_macro_indicator_without_currency():
    cfg = CsvAdapterConfig(
        field_map={"observation_time": "observed_at", "value": "val"},
        static_fields={
            "source_id": "MACRO-TEST",
            "provider": "BLS",
            "market": "MACRO",
            "instrument": "US_CPI_YOY",
            "observation_type": "MACRO_INDICATOR",
            "quote_type": "NOT_APPLICABLE",
            "unit": "percent",
            "retrieved_at": "2026-01-06T00:00:00Z",
            "source_url": "https://example.invalid/macro",
        },
    )
    csv_text = "observed_at,val\n2026-01-01T00:00:00Z,2.9\n"
    result = parse_csv_observations(StringIO(csv_text), cfg)
    assert len(result.observations) == 1
    assert result.observations[0].currency is None