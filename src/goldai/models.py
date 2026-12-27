
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, Numeric, String, Text, event
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Index

from goldai.db import Base


class DataSource(Base):
    __tablename__ = "data_sources"

    source_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    provider: Mapped[str] = mapped_column(String(120), index=True)
    source_name: Mapped[str] = mapped_column(String(160))
    base_url: Mapped[str] = mapped_column(Text)
    markets: Mapped[list[str]] = mapped_column(JSON)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="PENDING", index=True)
    terms_reference: Mapped[str | None] = mapped_column(Text, nullable=True)
    terms_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_by: Mapped[str] = mapped_column(String(255), default="system")
    ingestion_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    analytics_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    model_training_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    redistribution_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class MarketObservation(Base):
    __tablename__ = "market_observations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    source_id: Mapped[str] = mapped_column(String(40), ForeignKey("data_sources.source_id", ondelete="RESTRICT"),index=True,)
    provider: Mapped[str] = mapped_column(String(120), index=True)
    market: Mapped[str] = mapped_column(String(30), index=True)
    instrument: Mapped[str] = mapped_column(String(80), index=True)
    observation_type: Mapped[str] = mapped_column(String(30), index=True)
    quote_type: Mapped[str] = mapped_column(String(30), default="NOT_APPLICABLE")
    value: Mapped[Decimal] = mapped_column(Numeric(24, 8))
    currency: Mapped[str | None] = mapped_column(String(3), nullable=True)
    unit: Mapped[str] = mapped_column(String(40))
    observation_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    publication_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    first_seen_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    available_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    effective_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revision_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_url: Mapped[str] = mapped_column(Text)
    raw_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    record_status: Mapped[str] = mapped_column(String(20), default="QUARANTINED", index=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ingestion_batch_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("ingestion_batches.id", ondelete="RESTRICT"),nullable=True, index=True,)
    ingested_by: Mapped[str] = mapped_column(String(255), default="system")
    corroboration_ref: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # SHA-256 of normalized semantic observation content
    content_hash: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    # Links a changed version to the preceding observation
    revision_of_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("market_observations.id", ondelete="RESTRICT"), nullable=True, index=True,)
    
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        Index("idx_obs_status_time_id", "record_status", "observation_time", "id"),
        Index("idx_obs_status_source_avail", "record_status", "source_id", "available_at"),
        Index("idx_obs_status_market_inst_time", "record_status", "market", "instrument", "observation_time"),
        
        Index("idx_obs_source_content_hash", "source_id", "content_hash",),
    )

class IngestionBatch(Base):
    __tablename__ = "ingestion_batches"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    source_id: Mapped[str] = mapped_column(String(40), ForeignKey("data_sources.source_id", ondelete="RESTRICT"), index=True,)
    ingestion_format: Mapped[str] = mapped_column(String(20), default="CSV")
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="PROCESSING", index=True)
    rows_read: Mapped[int] = mapped_column(Integer, default=0)
    valid_rows: Mapped[int] = mapped_column(Integer, default=0)
    error_rows: Mapped[int] = mapped_column(Integer, default=0)
    inserted_rows: Mapped[int] = mapped_column(Integer, default=0)
    duplicate_rows: Mapped[int] = mapped_column(Integer, default=0)
    revision_rows: Mapped[int] = mapped_column(Integer, default=0)
    issues: Mapped[list[dict]] = mapped_column(JSON, default=list)
    initiated_by: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True,)

class MarketSnapshot(Base):
    __tablename__ = "market_snapshots"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    snapshot_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    cutoff_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    status: Mapped[str] = mapped_column(String(20), default="LOCKED", index=True)
    review_mode: Mapped[str] = mapped_column(String(30), default="DUAL_CONTROL")
    exception_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("exception_records.exception_id", ondelete="RESTRICT"), nullable=True, index=True,)
    flags: Mapped[list[str]] = mapped_column(JSON, default=list)
    observation_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class SnapshotObservation(Base):
    __tablename__ = "snapshot_observations"

    snapshot_id: Mapped[str] = mapped_column(ForeignKey("market_snapshots.id", ondelete="RESTRICT"), primary_key=True)
    observation_id: Mapped[str] = mapped_column(ForeignKey("market_observations.id", ondelete="RESTRICT"), primary_key=True)
    availability_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    __table_args__ = (Index("idx_snap_obs_observation_id", "observation_id"),)

class ForecastRecord(Base):
    __tablename__ = "forecast_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    snapshot_id: Mapped[str] = mapped_column(ForeignKey("market_snapshots.id", ondelete="RESTRICT"), index=True)
    target_code: Mapped[str] = mapped_column(String(50), index=True)
    provider: Mapped[str] = mapped_column(String(120), index=True)
    market: Mapped[str] = mapped_column(String(30), index=True)
    instrument: Mapped[str] = mapped_column(String(80), index=True)
    quote_type: Mapped[str] = mapped_column(String(30))
    currency: Mapped[str] = mapped_column(String(3))
    unit: Mapped[str] = mapped_column(String(40))
    horizon_days: Mapped[int] = mapped_column(Integer)
    horizon_convention: Mapped[str] = mapped_column(String(20), default="CALENDAR_DAYS")
    origin_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    target_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    model_name: Mapped[str] = mapped_column(String(120))
    model_version: Mapped[str] = mapped_column(String(80))
    review_mode: Mapped[str] = mapped_column(String(30), default="DUAL_CONTROL")
    point_forecast: Mapped[Decimal] = mapped_column(Numeric(24, 8))
    lower_quantile: Mapped[Decimal | None] = mapped_column(Numeric(24, 8), nullable=True)
    upper_quantile: Mapped[Decimal | None] = mapped_column(Numeric(24, 8), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    __table_args__ = (Index("idx_forecast_target_provider_created", "target_code", "provider", "created_at"),)

class ApprovalRecord(Base):
    __tablename__ = "approval_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    action: Mapped[str] = mapped_column(String(30), index=True)
    target_type: Mapped[str] = mapped_column(String(40), index=True)
    target_id: Mapped[str] = mapped_column(String(80), index=True)
    actor_id: Mapped[str] = mapped_column(String(255), index=True)
    actor_role: Mapped[str] = mapped_column(String(80))
    acted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    rationale: Mapped[str] = mapped_column(Text)
    evidence_ref: Mapped[str | None] = mapped_column(Text, nullable=True)
    previous_status: Mapped[str | None] = mapped_column(String(30), nullable=True)
    new_status: Mapped[str | None] = mapped_column(String(30), nullable=True)
    self_review_check: Mapped[str] = mapped_column(String(30), default="NOT_APPLICABLE")
    review_mode: Mapped[str | None] = mapped_column(String(30), nullable=True)

    __table_args__ = (Index("idx_audit_target_acted", "target_type", "target_id", "acted_at"),)

class ExceptionRecord(Base):
    __tablename__ = "exception_records"

    exception_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    rule_overridden: Mapped[str] = mapped_column(String(80), index=True)
    scope: Mapped[str] = mapped_column(Text)
    rationale: Mapped[str] = mapped_column(Text)
    effective_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    owner: Mapped[str] = mapped_column(String(255))
    external_reviewer: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="ACTIVE", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    __table_args__ = (Index("idx_exc_rule_status_window", "rule_overridden", "status", "effective_at", "expires_at"),)

class GovernanceState(Base):
    __tablename__ = "governance_state"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    review_mode: Mapped[str] = mapped_column(String(30), default="DUAL_CONTROL")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_by: Mapped[str] = mapped_column(String(255))


@event.listens_for(ApprovalRecord, "before_update")
def _approval_record_is_immutable(_mapper, _connection, _target):
    raise ValueError("approval records are append-only and cannot be updated!")


@event.listens_for(ApprovalRecord, "before_delete")
def _approval_record_cannot_be_deleted(_mapper, _connection, _target):
    raise ValueError("approval records are append-only and cannot be deleted!")