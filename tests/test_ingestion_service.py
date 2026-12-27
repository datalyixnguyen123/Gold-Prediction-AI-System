
import pytest

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from goldai.db import Base
from goldai.models import DataSource, MarketObservation
from goldai.schemas import ObservationCreate
from goldai.ingestion.ingestion import (
    CsvParseResult,
    CsvRowIssue,
)
from goldai.ingestion.service import (
    IngestionSourceError,
    process_ingestion_batch,
)


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    session = SessionLocal()
    source = DataSource(
        source_id="TEST-SOURCE",
        provider="Test Provider",
        source_name="Test Source",
        base_url="https://example.com",
        markets=["DOMESTIC"],
        status="APPROVED",
        ingestion_allowed=True,
        analytics_allowed=False,
        model_training_allowed=False,
        redistribution_allowed=False,
        created_by="test",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )

    session.add(source)
    session.commit()

    yield session

    session.close()
    engine.dispose()


def make_observation(
    value: str,
    retrieved_at: str = "2026-01-06T09:00:00+07:00",
    observation_time: str = "2026-01-06T08:00:00+07:00",
) -> ObservationCreate:
    return ObservationCreate(
        source_id="TEST-SOURCE",
        provider="Test Provider",
        market="DOMESTIC",
        instrument="SJC_GOLD_BAR",
        observation_type="PRICE",
        quote_type="BUY",
        value=Decimal(value),
        currency="VND",
        unit="VND/tael",
        observation_time=observation_time,
        retrieved_at=retrieved_at,
        source_url="https://example.com/gold",
    )

def parsed(*observations):
    return CsvParseResult(
        observations=tuple(observations),
        issues=(),
        rows_read=len(observations),
    )


def get_observations(db_session):
    return list(
        db_session.scalars(
            select(MarketObservation).order_by(
                MarketObservation.created_at,
                MarketObservation.id,
            )
        )
    )


def test_first_observation_is_new(db_session):
    batch = process_ingestion_batch(
        db_session,
        parsed(make_observation("82000000")),
        source_id="TEST-SOURCE",
        initiated_by="tester",
    )

    db_session.commit()

    observations = get_observations(db_session)

    assert batch.inserted_rows == 1
    assert batch.duplicate_rows == 0
    assert batch.revision_rows == 0
    assert len(observations) == 1
    assert observations[0].revision_of_id is None
    assert observations[0].record_status == "QUARANTINED"
    assert batch.status == "COMPLETED"


def test_same_content_is_duplicate(db_session):
    first = make_observation("82000000", observation_time="2026-01-06T10:00:00+07:00",)
    second = make_observation("82000000", observation_time="2026-01-06T03:00:00+00:00", retrieved_at="2026-01-06T10:00:00+07:00",)
    batch = process_ingestion_batch(
        db_session,
        parsed(first, second),
        source_id="TEST-SOURCE",
        initiated_by="tester",
    )

    db_session.commit()

    assert batch.inserted_rows == 1
    assert batch.duplicate_rows == 1
    assert batch.revision_rows == 0
    assert len(get_observations(db_session)) == 1


def test_changed_content_creates_revision(db_session):
    first = make_observation("82000000")
    second = make_observation("83000000")
    batch = process_ingestion_batch(
        db_session,
        parsed(first, second),
        source_id="TEST-SOURCE",
        initiated_by="tester",
    )

    db_session.commit()

    observations = get_observations(db_session)

    assert batch.inserted_rows == 1
    assert batch.revision_rows == 1
    assert len(observations) == 2

    assert observations[0].revision_of_id is None
    assert observations[1].revision_of_id == observations[0].id


def test_reverting_to_previous_value_creates_revision(db_session):
    observations = (
        make_observation("82000000"),
        make_observation("83000000"),
        make_observation("82000000"),
    )

    batch = process_ingestion_batch(
        db_session,
        parsed(*observations),
        source_id="TEST-SOURCE",
        initiated_by="tester",
    )

    db_session.commit()

    stored = get_observations(db_session)

    assert len(stored) == 3
    assert batch.inserted_rows == 1
    assert batch.revision_rows == 2

    assert stored[1].revision_of_id == stored[0].id
    assert stored[2].revision_of_id == stored[1].id


def test_batch_records_csv_row_errors(db_session):
    result = CsvParseResult(
        observations=(make_observation("82000000"),),
        issues=(CsvRowIssue(row_number=3, code="VALIDATION_ERROR", message="invalid price",),),
        rows_read=2,
    )

    batch = process_ingestion_batch(
        db_session,
        result,
        source_id="TEST-SOURCE",
        initiated_by="tester",
    )

    db_session.commit()

    assert batch.rows_read == 2
    assert batch.valid_rows == 1
    assert batch.error_rows == 1
    assert batch.inserted_rows == 1
    assert batch.status == "COMPLETED_WITH_ERRORS"
    assert batch.issues[0]["row_number"] == 3


def test_rejects_unapproved_source(db_session):
    source = db_session.get(DataSource, "TEST-SOURCE")
    source.status = "PENDING"
    db_session.commit()

    with pytest.raises(IngestionSourceError, match="not approved"):
        process_ingestion_batch(
            db_session,
            parsed(make_observation("82000000")),
            source_id="TEST-SOURCE",
            initiated_by="tester",
        )


def test_rejects_provider_spoofing(db_session):
    observation = make_observation("82000000").model_copy(update={"provider": "Fake Provider"})

    with pytest.raises(IngestionSourceError, match="provider"):
        process_ingestion_batch(
            db_session,
            parsed(observation),
            source_id="TEST-SOURCE",
            initiated_by="tester",
        )

def test_same_instant_with_different_timezone_is_same_identity(db_session):
    first = make_observation("82000000", observation_time="2026-01-06T10:00:00+07:00",)
    second = make_observation("83000000", observation_time="2026-01-06T03:00:00+00:00",)
    batch = process_ingestion_batch(
        db_session,
        parsed(first, second),
        source_id="TEST-SOURCE",
        initiated_by="tester",
    )

    db_session.commit()

    stored = get_observations(db_session)

    assert len(stored) == 2
    assert batch.inserted_rows == 1
    assert batch.revision_rows == 1

    assert stored[1].revision_of_id == stored[0].id