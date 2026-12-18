
import json
import re

from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Any, Literal
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    field_validator,
    model_validator,
)

SOURCE_ID_PATTERN = r"^[A-Z0-9][A-Z0-9_-]*$"
_SOURCE_ID_RE = re.compile(SOURCE_ID_PATTERN)
MAX_RAW_PAYLOAD_BYTES = 65_536  # 64 KB

class Market(str, Enum):
    DOMESTIC = "DOMESTIC"
    INTERNATIONAL = "INTERNATIONAL"
    FX = "FX"
    MACRO = "MACRO"


class ObservationType(str, Enum):
    PRICE = "PRICE"
    FX_RATE = "FX_RATE"
    MACRO_INDICATOR = "MACRO_INDICATOR"
    FLOW = "FLOW"


class QuoteType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"
    REFERENCE = "REFERENCE"
    CLOSE = "CLOSE"
    NOT_APPLICABLE = "NOT_APPLICABLE"

class RecordStatus(str, Enum):
    QUARANTINED = "QUARANTINED"
    VALIDATED = "VALIDATED"
    REJECTED = "REJECTED"
    REVOKED = "REVOKED"


class SourceStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    SUSPENDED = "SUSPENDED"
    REJECTED = "REJECTED"
    REVOKED = "REVOKED"


class ReviewMode(str, Enum):
    DUAL_CONTROL = "DUAL_CONTROL"
    SOLO_REVIEWED = "SOLO_REVIEWED"


class SnapshotStatus(str, Enum):
    LOCKED = "LOCKED"
    FLAGGED = "FLAGGED"


class ForecastTargetCode(str, Enum):
    XAU_USD_REFERENCE = "XAU_USD_REFERENCE"
    SJC_GOLD_BAR_BUY = "SJC_GOLD_BAR_BUY"
    SJC_GOLD_BAR_SELL = "SJC_GOLD_BAR_SELL"
    GOLD_RING_9999_BUY = "GOLD_RING_9999_BUY"
    GOLD_RING_9999_SELL = "GOLD_RING_9999_SELL"


class DataSourceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str = Field(min_length=2, max_length=40, pattern=SOURCE_ID_PATTERN)
    provider: str = Field(min_length=2, max_length=120)
    source_name: str = Field(min_length=2, max_length=160)
    base_url: HttpUrl
    markets: list[Market] = Field(min_length=1)
    description: str | None = Field(default=None, max_length=2000)

    @field_validator("markets")
    @classmethod
    def unique_markets(cls, value: list[Market]) -> list[Market]:
        if len(value) != len(set(value)):
            raise ValueError("markets must not contain duplicates")
        return value


class DataSourceReview(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: SourceStatus
    terms_reference: HttpUrl | None = None
    terms_reviewed_at: AwareDatetime | None = None
    ingestion_allowed: bool = False
    analytics_allowed: bool = False
    model_training_allowed: bool = False
    redistribution_allowed: bool = False
    rationale: str = Field(min_length=10, max_length=2000)

    @model_validator(mode="after")
    def validate_approval(self):
        if self.status == SourceStatus.APPROVED:
            if not self.terms_reference or not self.terms_reviewed_at:
                raise ValueError("approval requires terms reference and review timestamp")
            if not self.ingestion_allowed:
                raise ValueError("ingestion_allowed must be true before approval")
        return self


class DataSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    source_id: str
    provider: str
    source_name: str
    base_url: str
    markets: list[str]
    description: str | None
    status: SourceStatus
    terms_reference: str | None
    terms_reviewed_at: datetime | None
    reviewed_by: str | None
    created_by: str
    ingestion_allowed: bool
    analytics_allowed: bool
    model_training_allowed: bool
    redistribution_allowed: bool
    created_at: datetime
    updated_at: datetime


class ObservationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str = Field(min_length=2, max_length=40, pattern=SOURCE_ID_PATTERN)
    provider: str = Field(min_length=2, max_length=120)
    market: Market
    instrument: str = Field(min_length=2, max_length=80)
    observation_type: ObservationType
    quote_type: QuoteType = QuoteType.NOT_APPLICABLE
    value: Decimal
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    unit: str = Field(min_length=1, max_length=40)
    observation_time: AwareDatetime
    publication_time: AwareDatetime | None = None
    first_seen_time: AwareDatetime | None = None
    retrieved_at: AwareDatetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    available_at: AwareDatetime | None = None
    effective_at: AwareDatetime | None = None
    revision_time: AwareDatetime | None = None
    source_url: HttpUrl
    raw_payload: dict[str, Any] | None = None


    @field_validator("raw_payload")
    @classmethod
    def validate_raw_payload_size(cls, value: dict[str, Any] | None) -> dict[str, Any] | None:
        if value is not None:
            encoded = json.dumps(value, ensure_ascii=False).encode("utf-8")
            if len(encoded) > MAX_RAW_PAYLOAD_BYTES:
                raise ValueError(f"raw_payload exceeds maximum size of {MAX_RAW_PAYLOAD_BYTES} bytes")
        return value

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.upper()
        if not normalized.isalpha():
            raise ValueError("currency must contain three alphabetic ISO-style characters")
        return normalized

    @field_validator("value")
    @classmethod
    def finite_decimal(cls, value: Decimal) -> Decimal:
        if not value.is_finite():
            raise ValueError("value must be a finite decimal number")
        return value

    @model_validator(mode="after")
    def validate_observation_semantics(self):
        if self.observation_type in {ObservationType.PRICE, ObservationType.FX_RATE}:
            if self.value <= 0 or not self.currency:
                raise ValueError("price and FX observations require positive value and currency")
        if self.market == Market.FX and self.observation_type != ObservationType.FX_RATE:
            raise ValueError("FX market observations must use observation_type=FX_RATE")
        if self.market in {Market.DOMESTIC, Market.INTERNATIONAL} and self.observation_type != ObservationType.PRICE:
            raise ValueError("gold market observations must use observation_type=PRICE")
        return self


class ObservationReview(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal[RecordStatus.VALIDATED, RecordStatus.REJECTED]
    review_note: str = Field(min_length=5, max_length=2000)
    corroboration_ref: str | None = Field(default=None, max_length=2000)
    single_source: bool = False


class ObservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    source_id: str
    provider: str
    market: Market
    instrument: str
    observation_type: ObservationType
    quote_type: QuoteType
    value: Decimal
    currency: str | None
    unit: str
    observation_time: datetime
    publication_time: datetime | None
    first_seen_time: datetime | None
    retrieved_at: datetime
    available_at: datetime | None
    effective_at: datetime | None
    revision_time: datetime | None
    source_url: str
    record_status: RecordStatus
    reviewed_at: datetime | None
    reviewed_by: str | None
    ingested_by: str
    corroboration_ref: str | None
    review_note: str | None
    created_at: datetime


class SnapshotCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    snapshot_time: AwareDatetime
    cutoff_time: AwareDatetime

    @model_validator(mode="after")
    def cutoff_not_after_snapshot(self):
        if self.cutoff_time > self.snapshot_time:
            raise ValueError("cutoff_time cannot be later than snapshot_time")
        return self


class SnapshotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    snapshot_time: datetime
    cutoff_time: datetime
    status: SnapshotStatus
    observation_count: int
    review_mode: ReviewMode
    exception_id: UUID | None
    flags: list[str]
    created_at: datetime


class ForecastCreate(BaseModel):
    """Archive a forecast against an immutable, point-in-time snapshot."""

    model_config = ConfigDict(extra="forbid")
    snapshot_id: UUID
    target_code: ForecastTargetCode
    provider: str = Field(min_length=2, max_length=120)
    market: Market
    instrument: str = Field(min_length=2, max_length=80)
    quote_type: QuoteType
    currency: str = Field(min_length=3, max_length=3)
    unit: str = Field(min_length=1, max_length=40)
    horizon_days: Literal[7, 30]
    model_name: str = Field(min_length=2, max_length=120)
    model_version: str = Field(min_length=1, max_length=80)
    point_forecast: Decimal
    lower_quantile: Decimal | None = None
    upper_quantile: Decimal | None = None

    @field_validator("currency")
    @classmethod
    def normalize_forecast_currency(cls, value: str) -> str:
        normalized = value.upper()
        if not normalized.isalpha():
            raise ValueError("currency must contain three alphabetic characters!")
        return normalized

    @model_validator(mode="after")
    def validate_target_semantics(self):
        code = self.target_code
        if code == ForecastTargetCode.XAU_USD_REFERENCE:
            if self.market != Market.INTERNATIONAL or self.quote_type != QuoteType.REFERENCE:
                raise ValueError("XAU_USD_REFERENCE requires INTERNATIONAL market and REFERENCE quote!")
            if self.instrument.upper() not in {"XAUUSD", "XAU/USD"} or self.currency != "USD":
                raise ValueError("XAU_USD_REFERENCE requires XAUUSD instrument and USD currency!")
        else:
            if self.market != Market.DOMESTIC:
                raise ValueError("domestic gold targets require DOMESTIC market!")
            if self.currency != "VND":
                raise ValueError(f"{code.value} requires currency=VND")
            
            expected_quote = QuoteType.BUY if code.value.endswith("_BUY") else QuoteType.SELL
            if self.quote_type != expected_quote:
                raise ValueError(f"{code.value} requires quote_type={expected_quote.value}")
            if code in {ForecastTargetCode.SJC_GOLD_BAR_BUY, ForecastTargetCode.SJC_GOLD_BAR_SELL}:
                if self.instrument.upper() not in {"SJC", "SJC_GOLD_BAR"}:
                    raise ValueError("SJC target requires SJC or SJC_GOLD_BAR instrument!")
            if code in {ForecastTargetCode.GOLD_RING_9999_BUY, ForecastTargetCode.GOLD_RING_9999_SELL}:
                if self.instrument.upper() not in {"GOLD_RING_9999", "RING_9999"}:
                    raise ValueError("9999 gold-ring target requires GOLD_RING_9999 or RING_9999 instrument!")
        
        if not self.point_forecast.is_finite() or self.point_forecast <= 0:
            raise ValueError("point_forecast must be finite and positive!")
        
        for label, value in (("lower_quantile", self.lower_quantile), ("upper_quantile", self.upper_quantile)):
            if value is not None and (not value.is_finite() or value <= 0):
                raise ValueError(f"{label} must be finite and positive!")
        
        if self.lower_quantile is not None and self.upper_quantile is not None:
            if self.lower_quantile > self.upper_quantile:
                raise ValueError("quantile crossing: lower_quantile cannot exceed upper_quantile!")
        if self.lower_quantile is not None and self.point_forecast < self.lower_quantile:
            raise ValueError("point_forecast cannot be lower than lower_quantile!")
        if self.upper_quantile is not None and self.point_forecast > self.upper_quantile:
            raise ValueError("point_forecast cannot exceed upper_quantile!")

        return self


class ForecastRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    snapshot_id: UUID
    target_code: ForecastTargetCode
    provider: str
    market: Market
    instrument: str
    quote_type: QuoteType
    currency: str
    unit: str
    horizon_days: int
    horizon_convention: str
    origin_time: datetime
    target_time: datetime
    model_name: str
    model_version: str
    review_mode: ReviewMode
    snapshot_flagged: bool = False
    point_forecast: Decimal
    lower_quantile: Decimal | None
    upper_quantile: Decimal | None
    created_at: datetime


class ExceptionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rule_overridden: Literal["D-12_SELF_REVIEW"] = "D-12_SELF_REVIEW"
    scope: str = Field(min_length=3, max_length=1000)
    rationale: str = Field(min_length=10, max_length=2000)
    expires_at: AwareDatetime | None = None
    external_reviewer: str | None = Field(default=None, max_length=255)

    @field_validator("scope")
    @classmethod
    def validate_scope(cls, value: str) -> str:
        normalized = value.strip().upper()
        
        if normalized == "ALL_OBSERVATIONS":
            return normalized
        if not normalized.startswith("SOURCE:"):
            raise ValueError("scope must be ALL_OBSERVATIONS or SOURCE:<source_id>")
        
        source_id = normalized.split(":", 1)[1]
        if not (2 <= len(source_id) <= 40) or not _SOURCE_ID_RE.match(source_id):
            raise ValueError(f"SOURCE scope requires a valid source_id matching {SOURCE_ID_PATTERN}")
        
        return normalized


class ExceptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    exception_id: UUID
    rule_overridden: str
    scope: str
    rationale: str
    effective_at: datetime
    expires_at: datetime
    owner: str
    external_reviewer: str | None
    status: str
    created_at: datetime


class ReviewModeChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    review_mode: ReviewMode
    rationale: str = Field(min_length=10, max_length=2000)


class ApprovalRecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    action: str
    target_type: str
    target_id: str
    actor_id: str
    actor_role: str
    acted_at: datetime
    rationale: str
    evidence_ref: str | None
    previous_status: str | None
    new_status: str | None
    self_review_check: str
    review_mode: str | None


class ObservationRevoke(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rationale: str = Field(min_length=10, max_length=2000)
