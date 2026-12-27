

from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum

import hashlib
import json

from goldai.schemas import ObservationCreate


VERSION = 1

def to_utc_datetime(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Datetime must be timezone-aware!")

    return value.astimezone(timezone.utc)

def _normalize_decimal(value: Decimal) -> str:
    if not value.is_finite():
        raise ValueError("fingerprint value must be finite!")
    if value == 0:
        return "0"

    normalized = format(value, "f")
    if "." in normalized:
        normalized = normalized.rstrip("0").rstrip(".")

    return normalized


def _normalize_datetime(value: datetime | None) -> str | None:
    """
    Normalize timezone-aware datetime to UTC ISO-8601.
    Naive datetimes are rejected to prevent machine-local timezone differences from producing inconsistent fingerprints.
    """
    if value is None:
        return None

    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("fingerprint datetime must be timezone-aware!")

    utc_value = to_utc_datetime(value)
    
    return utc_value.isoformat(timespec="microseconds").replace("+00:00", "Z")


def _normalize_enum(value: Enum | str) -> str:
    return value.value if isinstance(value, Enum) else value


def canonical_observation(observation: ObservationCreate,) -> dict[str, object]:
    if not observation.value.is_finite():
        raise ValueError("fingerprint value must be finite!")

    return {
        "fingerprint_version": VERSION,
        "source_id": observation.source_id,
        "provider": observation.provider,
        "market": _normalize_enum(observation.market),
        "instrument": observation.instrument,
        "observation_type": _normalize_enum(observation.observation_type),
        "quote_type": _normalize_enum(observation.quote_type),
        "value": _normalize_decimal(observation.value),
        "currency": observation.currency,
        "unit": observation.unit,
        "observation_time": _normalize_datetime(observation.observation_time),
        "publication_time": _normalize_datetime(observation.publication_time),
        "effective_at": _normalize_datetime(observation.effective_at),
        "revision_time": _normalize_datetime(observation.revision_time),
    }


def compute_content_hash(observation: ObservationCreate,) -> str:
    """Compute SHA-256 fingerprint of canonical semantic content."""

    canonical_data = canonical_observation(observation)
    serialized = json.dumps(
        canonical_data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

