from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from goldai.db import Base

class MarketObservation(Base):
    __tablename__ = "market_observations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    source_id: Mapped[str] = mapped_column(String(40), index=True)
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
    raw_payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    record_status: Mapped[str] = mapped_column(String(20), default="QUARANTINED", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
