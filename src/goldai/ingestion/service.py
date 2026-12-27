

from __future__ import annotations

import json

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from goldai.models import DataSource, IngestionBatch, MarketObservation
from goldai.schemas import ObservationCreate
from goldai.ingestion.ingestion import CsvParseResult
from goldai.ingestion.fingerprint import (
    compute_content_hash,
    _normalize_datetime,
    to_utc_datetime,
)


class IngestionSourceError(ValueError):
    """Raised when a source is not authorized to ingest observations."""

def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _natural_identity(observation: ObservationCreate) -> tuple:
    return (
        observation.source_id,
        observation.market.value,
        observation.instrument,
        observation.observation_type.value,
        observation.quote_type.value,
        to_utc_datetime(observation.observation_time),
        observation.currency,
        observation.unit,
    )


def _identity_lock_key(identity: tuple) -> str:
    """Create a deterministic key for PostgreSQL transaction locking."""
    payload = [
        _normalize_datetime(value) if isinstance(value, datetime) else value
        for value in identity
    ]

    return json.dumps(
        payload,
        separators=(",", ":"),
        ensure_ascii=False,
    )


def _validate_source(
    db: Session,
    source_id: str,
    observations: tuple[ObservationCreate, ...],
) -> DataSource:
    source = db.get(DataSource, source_id)

    if source is None:
        raise IngestionSourceError("Source does not exist!")

    if source.status != "APPROVED":
        raise IngestionSourceError("Source is not approved!")

    if not source.ingestion_allowed:
        raise IngestionSourceError("Source ingestion is not permitted!")

    for observation in observations:
        if observation.source_id != source_id:
            raise IngestionSourceError("Observation source_id does not match the ingestion source!")

        if observation.provider != source.provider:
            raise IngestionSourceError("Observation provider does not match the registered source!")

        if observation.market.value not in source.markets:
            raise IngestionSourceError("Observation market is outside the source registry scope!")

    return source


def _lock_identities(db: Session, observations: tuple[ObservationCreate, ...],) -> None:
    """
    Serialize classification for identical natural identities.
    """

    bind = db.get_bind()
    if bind is None or bind.dialect.name != "postgresql":
        return

    keys = sorted({_identity_lock_key(_natural_identity(observation))
        for observation in observations
    })
    for key in keys:
        db.execute(
            text("SELECT pg_advisory_xact_lock(hashtextextended(:identity_key, 0))"),
            {"identity_key": key},
        )


def _find_latest_observation(
    db: Session,
    observation: ObservationCreate,
    observation_time: datetime,
) -> MarketObservation | None:
    statement = (
        select(MarketObservation)
        .where(
            MarketObservation.source_id == observation.source_id,
            MarketObservation.market == observation.market.value,
            MarketObservation.instrument == observation.instrument,
            MarketObservation.observation_type == observation.observation_type.value,
            MarketObservation.quote_type == observation.quote_type.value,
            MarketObservation.observation_time == observation_time,
            MarketObservation.currency == observation.currency,
            MarketObservation.unit == observation.unit,
        )
        .order_by(
            MarketObservation.created_at.desc(),
            MarketObservation.id.desc(),
        ).limit(1)
    )

    return db.scalars(statement).first()


def _create_observation(
    observation: ObservationCreate,
    observation_time: datetime,
    content_hash: str,
    initiated_by: str,
    revision_of_id: str | None,
    ingestion_batch_id: str,
) -> MarketObservation:
    return MarketObservation(
        id=str(uuid4()),
        source_id=observation.source_id,
        provider=observation.provider,
        market=observation.market.value,
        instrument=observation.instrument,
        observation_type=observation.observation_type.value,
        quote_type=observation.quote_type.value,
        value=observation.value,
        currency=observation.currency,
        unit=observation.unit,
        observation_time=observation_time,
        publication_time=observation.publication_time,
        first_seen_time=observation.first_seen_time,
        retrieved_at=observation.retrieved_at,
        available_at=observation.available_at,
        effective_at=observation.effective_at,
        revision_time=observation.revision_time,
        source_url=str(observation.source_url),
        raw_payload=observation.raw_payload,
        record_status="QUARANTINED",
        ingested_by=initiated_by,
        content_hash=content_hash,
        revision_of_id=revision_of_id,
        ingestion_batch_id=ingestion_batch_id,
        created_at=_utc_now(),
    )

def process_ingestion_batch(
    db: Session,
    parsed: CsvParseResult,
    *,
    source_id: str,
    initiated_by: str,
    file_name: str | None = None,
    file_sha256: str | None = None,
) -> IngestionBatch:
    """
    Persist a parsed CSV batch. All newly inserted observations remain QUARANTINED.
    """

    observations = parsed.observations
    _validate_source(db, source_id, observations)
    _lock_identities(db, observations)
    now = _utc_now()
    batch = IngestionBatch(
        id=str(uuid4()),
        source_id=source_id,
        ingestion_format="CSV",
        file_name=file_name,
        file_sha256=file_sha256,
        status="PROCESSING",
        rows_read=parsed.rows_read,
        valid_rows=len(observations),
        error_rows=len(parsed.issues),
        inserted_rows=0,
        duplicate_rows=0,
        revision_rows=0,
        issues=[
            {
                "row_number": issue.row_number,
                "code": issue.code,
                "message": issue.message,
            }
            for issue in parsed.issues
        ],
        initiated_by=initiated_by,
        created_at=now,
    )

    db.add(batch)
    db.flush()

    for observation in observations:
        observation_time = to_utc_datetime(observation.observation_time)
        content_hash = compute_content_hash(observation)
        latest = _find_latest_observation(db, observation, observation_time)

        if latest is not None and latest.content_hash == content_hash:
            batch.duplicate_rows += 1
            continue

        revision_of_id = latest.id if latest is not None else None
        new_observation = _create_observation(
            observation=observation,
            observation_time=observation_time,
            content_hash=content_hash,
            initiated_by=initiated_by,
            revision_of_id=revision_of_id,
            ingestion_batch_id=batch.id,
        )

        db.add(new_observation)
        db.flush()

        if revision_of_id is None:
            batch.inserted_rows += 1
        else:
            batch.revision_rows += 1

    batch.status = ("COMPLETED_WITH_ERRORS" if batch.error_rows > 0 else "COMPLETED")
    batch.completed_at = _utc_now()

    db.flush()

    return batch
