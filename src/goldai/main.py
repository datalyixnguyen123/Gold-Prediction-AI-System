import json
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import select, text, SQLAlchemyError
from sqlalchemy.orm import Session
from goldai.config import get_settings
from goldai.db import Base, engine, get_db
from goldai.models import MarketObservation
from goldai.schemas import Market, ObservationCreate, ObservationRead, RecordStatus
from sqlite3 import IntegrityError

settings = get_settings()
@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.auto_create_schema:
        Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title=settings.app_name, version="0.1.0", description="Gold market intelligence and decision-support API.", lifespan=lifespan)

@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="database unavailable!") from exc

@app.post(f"{settings.api_prefix}/observations", response_model=ObservationRead, status_code=201)
def create_observation(payload: ObservationCreate, db: Session = Depends(get_db)):
    observation = MarketObservation(
        id=str(uuid4()), source_id=payload.source_id, provider=payload.provider,
        market=payload.market.value, instrument=payload.instrument,
        observation_type=payload.observation_type.value, quote_type=payload.quote_type.value,
        value=payload.value, currency=payload.currency, unit=payload.unit,
        observation_time=payload.observation_time, publication_time=payload.publication_time,
        first_seen_time=payload.first_seen_time, retrieved_at=payload.retrieved_at,
        available_at=payload.available_at, effective_at=payload.effective_at,
        revision_time=payload.revision_time, source_url=str(payload.source_url),
        raw_payload=json.dumps(payload.raw_payload, ensure_ascii=False) if payload.raw_payload else None,
        record_status=RecordStatus.QUARANTINED.value, created_at=datetime.now(timezone.utc),
    )
    try:
        db.add(observation)
        db.commit()
        db.refresh(observation)
        return observation
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code = status.HTTP_409_CONFLICT, detail="Existed observation result!",) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code = status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error when trying to save observation result!",) from exc


@app.get(f"{settings.api_prefix}/observations", response_model=list[ObservationRead])
def list_observations(
    market: Market | None = None, instrument: str | None = Query(default=None, max_length=80),
    status: RecordStatus = RecordStatus.QUARANTINED, limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0), db: Session = Depends(get_db),
):
    statement = select(MarketObservation).where(MarketObservation.record_status == status.value)
    if market:
        statement = statement.where(MarketObservation.market == market.value)
    if instrument:
        statement = statement.where(MarketObservation.instrument == instrument)
    statement = statement.order_by(MarketObservation.observation_time.desc()).limit(limit).offset(offset)
    return list(db.scalars(statement).all())
