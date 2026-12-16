from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import UUID
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator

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

class ObservationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str = Field(min_length=2, max_length=40)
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

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.upper()
        if not normalized.isalpha():
            raise ValueError("currency must contain three alphabetic ISO-style characters!")
        return normalized

    @field_validator("value")
    @classmethod
    def finite_decimal(cls, value: Decimal) -> Decimal:
        if not value.is_finite():
            raise ValueError("value must be a finite decimal number!")
        return value

    @model_validator(mode="after")
    def validate_observation_semantics(self):
        if self.observation_type in {ObservationType.PRICE, ObservationType.FX_RATE}:
            if self.value <= 0:
                raise ValueError("price and FX observations must be greater than zero!")
            if not self.currency:
                raise ValueError("currency is required for price and FX observations!")
        if self.market == Market.FX and self.observation_type != ObservationType.FX_RATE:
            raise ValueError("FX market observations must use observation_type=FX_RATE!")
        if self.market in {Market.DOMESTIC, Market.INTERNATIONAL} and self.observation_type != ObservationType.PRICE:
            raise ValueError("gold market observations must use observation_type=PRICE!")
        return self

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
    created_at: datetime
