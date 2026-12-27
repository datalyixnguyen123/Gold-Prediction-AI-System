

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping, TextIO

from pydantic import ValidationError

from goldai.schemas import ObservationCreate


REQUIRED_OBSERVATION_FIELDS = frozenset(
    {
        "source_id",
        "provider",
        "market",
        "instrument",
        "observation_type",
        "quote_type",
        "value",
        "unit",
        "observation_time",
        "retrieved_at",
        "source_url",
    }
)

TRUSTED_SOURCE_FIELDS = frozenset({
    "source_id",
    "provider",
})

RESERVED_ADAPTER_FIELDS = frozenset({"raw_payload"})


class CsvAdapterError(ValueError):
    """Raised when a CSV file cannot be interpreted using its mapping."""
@dataclass(frozen=True)
class CsvAdapterConfig:
    field_map: Mapping[str, str]
    static_fields: Mapping[str, Any]
    delimiter: str = ","
    max_rows: int = 10_000

    def __post_init__(self) -> None:
        if len(self.delimiter) != 1:
            raise ValueError("delimiter must be exactly one character!")
        if self.max_rows < 1:
            raise ValueError("max_rows must >= 1")

        field_map_keys = set(self.field_map)
        static_keys = set(self.static_fields)
        
        if field_map_keys.intersection(static_keys):
            raise ValueError("a field cannot be defined in both 'field_map' and 'static_fields'!")

        reserved_used = (field_map_keys | static_keys) & RESERVED_ADAPTER_FIELDS
        if reserved_used:
            names = ", ".join(sorted(reserved_used))
            raise ValueError(f"reserved adapter field(s) cannot be configured: {names}!")

        model_fields = set(ObservationCreate.model_fields)
        unknown_fields = (field_map_keys | static_keys) - model_fields
        if unknown_fields:
            names = ", ".join(sorted(unknown_fields))
            raise ValueError(f"unknown ObservationCreate field(s): {names}!")

        missing = REQUIRED_OBSERVATION_FIELDS - field_map_keys - static_keys
        if missing:
            names = ", ".join(sorted(missing))
            raise ValueError(f"required observation field(s) are not mapped or configured: {names}!")

        empty_headers = [target for target, header in self.field_map.items() if not header.strip()]
        if empty_headers:
            raise ValueError("header names must not be empty!")

        untrusted_source_fields = TRUSTED_SOURCE_FIELDS & field_map_keys
        if untrusted_source_fields:
            names = ", ".join(sorted(untrusted_source_fields))
            raise ValueError(f"source registry field(s) must be provided through static_fields: {names}!")
        
        object.__setattr__(self, "field_map",
            MappingProxyType({target: header.strip() for target, header in self.field_map.items()}),
        )
        object.__setattr__(self, "static_fields",
            MappingProxyType(dict(self.static_fields)),
        )


@dataclass(frozen=True)
class CsvRowIssue:
    row_number: int
    code: str
    message: str


@dataclass(frozen=True)
class CsvParseResult:
    observations: tuple[ObservationCreate, ...] = field(default_factory=tuple)
    issues: tuple[CsvRowIssue, ...] = field(default_factory=tuple)
    rows_read: int = 0


def _validation_message(error: ValidationError) -> str:
    details = []
    for item in error.errors(include_url=False):
        location = ".".join(str(part) for part in item["loc"]) or "row"
        details.append(f"{location}: {item['msg']}")
    return "; ".join(details)


def parse_csv_observations(file: TextIO, config: CsvAdapterConfig) -> CsvParseResult:
    reader = csv.DictReader(file, delimiter=config.delimiter, strict=True)
    headers = reader.fieldnames
    
    if not headers:
        raise CsvAdapterError("CSV file is empty or has no header row!")

    normalized_headers = [header.strip() if header is not None else "" for header in headers]
    if any(not header for header in normalized_headers):
        raise CsvAdapterError("CSV contains an empty column name!")
    if len(normalized_headers) != len(set(normalized_headers)):
        raise CsvAdapterError("CSV contains duplicate column names!")

    required_headers = set(config.field_map.values())
    missing_headers = required_headers - set(normalized_headers)
    if missing_headers:
        names = ", ".join(sorted(missing_headers))
        raise CsvAdapterError(f"CSV is missing mapped column(s): {names}")


    reader.fieldnames = normalized_headers
    observations: list[ObservationCreate] = []
    issues: list[CsvRowIssue] = []
    rows_read = 0
    try:
        for row_number, row in enumerate(reader, start=2):
            rows_read += 1
            if rows_read > config.max_rows:
                raise CsvAdapterError(f"CSV exceeds the configured limit of {config.max_rows} data rows!")
            if None in row:
                issues.append(CsvRowIssue(row_number, "EXTRA_COLUMNS", "row contains more values than the header!"))
                continue

            payload = dict(config.static_fields)
            for target_field, source_header in config.field_map.items():
                raw_value = row.get(source_header)
                if isinstance(raw_value, str):
                    raw_value = raw_value.strip()
                    if raw_value == "":
                        raw_value = None
                payload[target_field] = raw_value

            payload["raw_payload"] = {
                "ingestion_format": "csv",
                "row_number": row_number,
                "raw_row": row,
            }

            try:
                observations.append(ObservationCreate.model_validate(payload))
            except ValidationError as exc:
                issues.append(CsvRowIssue(row_number, "VALIDATION_ERROR", _validation_message(exc)))

    except csv.Error as exc:
        raise CsvAdapterError(f"malformed CSV: {exc}") from exc

    return CsvParseResult(
        observations=tuple(observations),
        issues=tuple(issues),
        rows_read=rows_read,
    )