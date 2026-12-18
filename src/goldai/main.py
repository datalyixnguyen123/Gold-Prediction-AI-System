
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from goldai.auth import Actor, get_current_actor, require_roles
from goldai.config import get_settings
from goldai.db import Base, get_engine, get_db, get_session_factory

from goldai.models import (
    ApprovalRecord,
    DataSource,
    ExceptionRecord,
    ForecastRecord,
    GovernanceState,
    MarketObservation,
    MarketSnapshot,
    SnapshotObservation,
)
from goldai.schemas import (
    ApprovalRecordRead,
    DataSourceCreate,
    DataSourceRead,
    DataSourceReview,
    ExceptionCreate,
    ExceptionRead,
    ForecastCreate,
    ForecastRead,
    ForecastTargetCode,
    Market,
    ObservationCreate,
    ObservationRead,
    ObservationReview,
    ObservationRevoke,
    RecordStatus,
    ReviewMode,
    ReviewModeChange,
    SnapshotCreate,
    SnapshotRead,
    SourceStatus,
)

settings = get_settings()
SOURCE_OWNER = "source_compliance_owner"
DATA_STEWARD = "market_data_steward"
PROJECT_OWNER = "project_owner"


@asynccontextmanager
async def lifespan(_: FastAPI):
    current_settings = get_settings()
    
    if current_settings.auto_create_schema:
        Base.metadata.create_all(bind=get_engine())
    with get_session_factory()() as db:
        get_governance_state(db)
        db.commit()

    yield

def _commit_or_raise(db: Session, conflict_detail: str = "database constraint violation") -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=conflict_detail,
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="database operation failed",
        ) from exc


app = FastAPI(
    title=settings.app_name,
    version="0.4.1",
    description="Gold market intelligence and decision-support API.",
    lifespan=lifespan,
)


def as_utc(value: datetime) -> datetime:
    """SQLite may return naive datetimes for timezone-aware columns; interpret them as UTC."""
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def actor_role(actor: Actor, preferred: str) -> str:
    if preferred in actor.roles:
        return preferred
    
    return sorted(actor.roles)[0] if actor.roles else "authenticated_user"


def add_audit(
    db: Session,
    *,
    action: str,
    target_type: str,
    target_id: str,
    actor: Actor,
    rationale: str,
    previous_status: str | None = None,
    new_status: str | None = None,
    self_review_check: str = "NOT_APPLICABLE",
    review_mode: str | None = None,
    evidence_ref: str | None = None,
) -> ApprovalRecord:
    target_roles = {
        "SOURCE": SOURCE_OWNER,
        "OBSERVATION": DATA_STEWARD,
        "EXCEPTION": PROJECT_OWNER,
        "GOVERNANCE": PROJECT_OWNER,
    }
    preferred_role = target_roles.get(target_type)
    resolved_role = preferred_role if preferred_role in actor.roles else actor_role(
        actor, PROJECT_OWNER if PROJECT_OWNER in actor.roles else DATA_STEWARD
    )
    record = ApprovalRecord(
        id=str(uuid4()),
        action=action,
        target_type=target_type,
        target_id=target_id,
        actor_id=actor.subject,
        actor_role=resolved_role,
        acted_at=datetime.now(timezone.utc),
        rationale=rationale,
        evidence_ref=evidence_ref,
        previous_status=previous_status,
        new_status=new_status,
        self_review_check=self_review_check,
        review_mode=review_mode,
    )
    db.add(record)
    return record


def get_governance_state(db: Session) -> GovernanceState:
    state = db.get(GovernanceState, 1)
    if state is None:
        state = GovernanceState(
            id=1,
            review_mode=get_settings().default_review_mode,
            updated_at=datetime.now(timezone.utc),
            updated_by="system-bootstrap",
        )
        db.add(state)
        db.flush()
    return state


def active_self_review_exception(db: Session, now: datetime, source_id: str | None = None, require_global: bool = False) -> ExceptionRecord | None:
    candidates = db.scalars(
        select(ExceptionRecord).where(
            ExceptionRecord.rule_overridden == "D-12_SELF_REVIEW",
            ExceptionRecord.status == "ACTIVE",
            ExceptionRecord.effective_at <= now,
            ExceptionRecord.expires_at > now,
        ).order_by(ExceptionRecord.expires_at.desc())
    ).all()
    for candidate in candidates:
        if candidate.scope == "ALL_OBSERVATIONS":
            return candidate
        if not require_global and source_id and candidate.scope == f"SOURCE:{source_id}":
            return candidate
        
    return None


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="database unavailable") from exc


@app.post(
    f"{settings.api_prefix}/sources",
    response_model=DataSourceRead,
    status_code=status.HTTP_201_CREATED,
)

def register_source(
    payload: DataSourceCreate,
    actor: Actor = Depends(get_current_actor),
    db: Session = Depends(get_db),
):
    if db.get(DataSource, payload.source_id):
        raise HTTPException(status_code=409, detail="source_id already exists!")
    now = datetime.now(timezone.utc)
    source = DataSource(
        source_id=payload.source_id,
        provider=payload.provider,
        source_name=payload.source_name,
        base_url=str(payload.base_url),
        markets=[market.value for market in payload.markets],
        description=payload.description,
        status=SourceStatus.PENDING.value,
        ingestion_allowed=False,
        analytics_allowed=False,
        model_training_allowed=False,
        redistribution_allowed=False,
        created_by=actor.subject,
        created_at=now,
        updated_at=now,
    )
    db.add(source)
    _commit_or_raise(db, "source_id already exists!")
    db.refresh(source)
    return source


@app.get(f"{settings.api_prefix}/sources", response_model=list[DataSourceRead])
def list_sources(
    source_status: SourceStatus | None = Query(default=None, alias="status"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _actor: Actor = Depends(get_current_actor),
    db: Session = Depends(get_db),
):
    statement = select(DataSource)
    if source_status:
        statement = statement.where(DataSource.status == source_status.value)
    statement = statement.order_by(DataSource.created_at.desc()).limit(limit).offset(offset)
    return list(db.scalars(statement).all())


@app.post(f"{settings.api_prefix}/sources/{{source_id}}/review", response_model=DataSourceRead)
def review_source(
    source_id: str,
    payload: DataSourceReview,
    actor: Actor = Depends(require_roles(SOURCE_OWNER)),
    db: Session = Depends(get_db),
):
    source = db.get(DataSource, source_id)
    if source is None:
        raise HTTPException(status_code=404, detail="source not found")
    if payload.status == SourceStatus.PENDING:
        raise HTTPException(status_code=422, detail="review action cannot return a source to PENDING")
    previous = source.status
    source.status = payload.status.value
    source.terms_reference = str(payload.terms_reference) if payload.terms_reference else None
    source.terms_reviewed_at = payload.terms_reviewed_at
    source.reviewed_by = actor.subject
    source.ingestion_allowed = payload.ingestion_allowed if payload.status == SourceStatus.APPROVED else False
    source.analytics_allowed = payload.analytics_allowed if payload.status == SourceStatus.APPROVED else False
    source.model_training_allowed = payload.model_training_allowed if payload.status == SourceStatus.APPROVED else False
    source.redistribution_allowed = payload.redistribution_allowed if payload.status == SourceStatus.APPROVED else False
    source.updated_at = datetime.now(timezone.utc)
    action = {
        SourceStatus.APPROVED: "APPROVE",
        SourceStatus.REJECTED: "REJECT",
        SourceStatus.SUSPENDED: "SUSPEND",
        SourceStatus.REVOKED: "REVOKE",
    }[payload.status]
    add_audit(
        db, action=action, target_type="SOURCE", target_id=source_id, actor=actor,
        rationale=payload.rationale, previous_status=previous, new_status=source.status,
        evidence_ref=str(payload.terms_reference) if payload.terms_reference else None,
    )
    _commit_or_raise(db, "failed to review source due to a constraint violation!")
    db.refresh(source)
    return source


@app.post(
    f"{settings.api_prefix}/observations",
    response_model=ObservationRead,
    status_code=status.HTTP_201_CREATED,
)
def create_observation(
    payload: ObservationCreate,
    actor: Actor = Depends(get_current_actor),
    db: Session = Depends(get_db),
):
    source = db.get(DataSource, payload.source_id)
    if source is None:
        raise HTTPException(status_code=422, detail="unknown source_id; register the source first!")
    if source.status != SourceStatus.APPROVED.value or not source.ingestion_allowed:
        raise HTTPException(status_code=409, detail="source is not approved for ingestion!")
    if payload.provider != source.provider:
        raise HTTPException(status_code=422, detail="provider does not match the registered source!")
    if payload.market.value not in source.markets:
        raise HTTPException(status_code=422, detail="market is outside the registered source scope!")

    observation = MarketObservation(
        id=str(uuid4()), source_id=payload.source_id, provider=payload.provider,
        market=payload.market.value, instrument=payload.instrument,
        observation_type=payload.observation_type.value, quote_type=payload.quote_type.value,
        value=payload.value, currency=payload.currency, unit=payload.unit,
        observation_time=payload.observation_time, publication_time=payload.publication_time,
        first_seen_time=payload.first_seen_time, retrieved_at=payload.retrieved_at,
        available_at=payload.available_at, effective_at=payload.effective_at,
        revision_time=payload.revision_time, source_url=str(payload.source_url),
        raw_payload=payload.raw_payload, record_status=RecordStatus.QUARANTINED.value,
        ingested_by=actor.subject, created_at=datetime.now(timezone.utc),
    )
    db.add(observation)
    _commit_or_raise(db, "observation violates database constraints!")
    db.refresh(observation)
    return observation


@app.post(f"{settings.api_prefix}/observations/{{observation_id}}/review", response_model=ObservationRead)
def review_observation(
    observation_id: str,
    payload: ObservationReview,
    actor: Actor = Depends(require_roles(DATA_STEWARD)),
    db: Session = Depends(get_db),
):
    observation = db.get(MarketObservation, observation_id)
    if observation is None:
        raise HTTPException(status_code=404, detail="observation not found!")
    source = db.get(DataSource, observation.source_id)
    if source is None or source.status != SourceStatus.APPROVED.value or not source.analytics_allowed:
        raise HTTPException(status_code=409, detail="source is not approved for analytics review!")
    if observation.record_status != RecordStatus.QUARANTINED.value:
        raise HTTPException(status_code=409, detail="only QUARANTINED observations can be reviewed!")

    now = datetime.now(timezone.utc)
    governance = get_governance_state(db)
    same_actor = actor.subject == observation.ingested_by
    self_review_check = "PASSED"
    
    if governance.review_mode == ReviewMode.DUAL_CONTROL.value and same_actor:
        raise HTTPException(status_code=403, detail="DUAL_CONTROL forbids reviewing your own observation!")
    if governance.review_mode == ReviewMode.SOLO_REVIEWED.value and same_actor:
        exception = active_self_review_exception(db, now, source_id=observation.source_id)
        if exception is None:
            raise HTTPException(status_code=409, detail="active D-12_SELF_REVIEW exception required!")
    
        min_delay_hours = get_settings().solo_review_min_delay_hours
        if now - as_utc(observation.created_at) < timedelta(hours=min_delay_hours):
            raise HTTPException(status_code=409, detail=f"self-review requires at least {min_delay_hours} hours after ingestion!",)
        
        if not payload.corroboration_ref and not payload.single_source:
            raise HTTPException(status_code=422, detail="provide corroboration_ref or explicitly mark SINGLE_SOURCE!")
        self_review_check = "EXCEPTION_APPLIED"
    
    elif payload.corroboration_ref:
        self_review_check = "CORROBORATED"

    previous = observation.record_status
    observation.record_status = payload.status.value
    observation.reviewed_at = now
    observation.reviewed_by = actor.subject
    observation.corroboration_ref = payload.corroboration_ref or ("SINGLE_SOURCE" if payload.single_source else None)
    observation.review_note = payload.review_note
    add_audit(
        db,
        action="APPROVE" if payload.status == RecordStatus.VALIDATED else "REJECT",
        target_type="OBSERVATION", target_id=observation.id, actor=actor,
        rationale=payload.review_note, previous_status=previous,
        new_status=observation.record_status, self_review_check=self_review_check,
        review_mode=governance.review_mode, evidence_ref=observation.corroboration_ref,
    )
    _commit_or_raise(db, "failed to review observation due to a constraint violation!")
    db.refresh(observation)
    return observation


@app.post(f"{settings.api_prefix}/observations/{{observation_id}}/revoke", response_model=ObservationRead)
def revoke_observation(
    observation_id: str,
    payload: ObservationRevoke,
    actor: Actor = Depends(require_roles(DATA_STEWARD)),
    db: Session = Depends(get_db),
):
    observation = db.get(MarketObservation, observation_id)
    if observation is None:
        raise HTTPException(status_code=404, detail="observation not found")
    if observation.record_status == RecordStatus.REVOKED.value:
        raise HTTPException(status_code=409, detail="observation is already revoked")
    
    previous = observation.record_status
    observation.record_status = RecordStatus.REVOKED.value
    governance = get_governance_state(db)
    add_audit(
        db, action="REVOKE", target_type="OBSERVATION", target_id=observation.id,
        actor=actor, rationale=payload.rationale, previous_status=previous,
        new_status=observation.record_status, review_mode=governance.review_mode,
    )

    memberships = db.scalars(select(SnapshotObservation).where(SnapshotObservation.observation_id == observation.id)).all()
    snapshot_ids = [m.snapshot_id for m in memberships]
    
    if snapshot_ids:
        snapshots = db.scalars(select(MarketSnapshot).where(MarketSnapshot.id.in_(snapshot_ids))).all()
        flag_value = f"OBSERVATION_REVOKED:{observation.id}"
        for snapshot in snapshots:
            snapshot.status = "FLAGGED"
            if flag_value not in snapshot.flags:
                snapshot.flags = [*snapshot.flags, flag_value]
    
    _commit_or_raise(db, "failed to revoke observation!")
    db.refresh(observation)
    return observation


@app.get(f"{settings.api_prefix}/observations", response_model=list[ObservationRead])
def list_observations(
    market: Market | None = None,
    instrument: str | None = Query(default=None, max_length=80),
    record_status: RecordStatus = Query(default=RecordStatus.QUARANTINED, alias="status"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _actor: Actor = Depends(get_current_actor),
    db: Session = Depends(get_db),
):
    statement = select(MarketObservation).where(MarketObservation.record_status == record_status.value)
    
    if market:
        statement = statement.where(MarketObservation.market == market.value)
    if instrument:
        statement = statement.where(MarketObservation.instrument == instrument)
    
    statement = statement.order_by(MarketObservation.observation_time.desc()).limit(limit).offset(offset)
    return list(db.scalars(statement).all())


@app.post(f"{settings.api_prefix}/exceptions", response_model=ExceptionRead, status_code=201)
def create_exception(
    payload: ExceptionCreate,
    actor: Actor = Depends(require_roles(PROJECT_OWNER)),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    expires_at = as_utc(payload.expires_at) if payload.expires_at else now + timedelta(days=90)
    
    if expires_at <= now:
        raise HTTPException(status_code=422, detail="expires_at must be in the future!")
    if expires_at > now + timedelta(days=90):
        raise HTTPException(status_code=422, detail="SOLO_REVIEWED exceptions cannot exceed 90 days!")
    
    exception = ExceptionRecord(
        exception_id=str(uuid4()), rule_overridden=payload.rule_overridden,
        scope=payload.scope, rationale=payload.rationale, effective_at=now,
        expires_at=expires_at, owner=actor.subject,
        external_reviewer=payload.external_reviewer, status="ACTIVE", created_at=now,
    )
    
    db.add(exception)
    add_audit(
        db, action="APPROVE", target_type="EXCEPTION", target_id=exception.exception_id,
        actor=actor, rationale=payload.rationale, new_status="ACTIVE",
        self_review_check="EXCEPTION_CREATED",
    )
    _commit_or_raise(db, "exception violates database constraints!")
    db.refresh(exception)
    return exception


@app.get(f"{settings.api_prefix}/exceptions", response_model=list[ExceptionRead])
def list_exceptions(_actor: Actor = Depends(get_current_actor), db: Session = Depends(get_db)):
    return list(db.scalars(select(ExceptionRecord).order_by(ExceptionRecord.created_at.desc())).all())


@app.post(f"{settings.api_prefix}/governance/review-mode")
def change_review_mode(
    payload: ReviewModeChange,
    actor: Actor = Depends(require_roles(PROJECT_OWNER)),
    db: Session = Depends(get_db),
):
    state = get_governance_state(db)
    previous = state.review_mode
    
    if payload.review_mode == ReviewMode.SOLO_REVIEWED:
        if active_self_review_exception(db, datetime.now(timezone.utc), require_global=True) is None:
            raise HTTPException(status_code=409, detail="active D-12_SELF_REVIEW exception required")
    
    state.review_mode = payload.review_mode.value
    state.updated_at = datetime.now(timezone.utc)
    state.updated_by = actor.subject
    add_audit(
        db, action="MODE_CHANGE", target_type="GOVERNANCE", target_id="1",
        actor=actor, rationale=payload.rationale, previous_status=previous,
        new_status=state.review_mode, review_mode=state.review_mode,
    )
    _commit_or_raise(db, "failed to update governance review mode!")
    
    return {"review_mode": state.review_mode, "updated_at": state.updated_at, "updated_by": state.updated_by}


@app.get(f"{settings.api_prefix}/governance/review-mode")
def read_review_mode(_actor: Actor = Depends(get_current_actor), db: Session = Depends(get_db)):
    state = db.get(GovernanceState, 1)
    if state is None:
        raise HTTPException(status_code=503, detail="governance state is not initialized!")
    
    return {"review_mode": state.review_mode, "updated_at": state.updated_at, "updated_by": state.updated_by}


@app.get(f"{settings.api_prefix}/audit/{{target_type}}/{{target_id}}", response_model=list[ApprovalRecordRead])
def read_audit(
    target_type: str,
    target_id: str,
    _actor: Actor = Depends(get_current_actor),
    db: Session = Depends(get_db),
):
    statement = select(ApprovalRecord).where(ApprovalRecord.target_type == target_type.upper(), ApprovalRecord.target_id == target_id).order_by(ApprovalRecord.acted_at.asc())
    
    return list(db.scalars(statement).all())

def resolve_snapshot_exception(
    db: Session,
    *,
    review_mode: str,
    source_ids: set[str],
    now: datetime,
) -> ExceptionRecord | None:
    if review_mode != ReviewMode.SOLO_REVIEWED.value:
        return None

    global_exception = active_self_review_exception(db, now, require_global=True)
    if global_exception is not None:
        return global_exception

    source_exceptions = [
        active_self_review_exception(db, now, source_id=src_id)
        for src_id in sorted(source_ids)
    ]
    if source_exceptions and all(exc is not None for exc in source_exceptions):
        return source_exceptions[0]

    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="an active D-12_SELF_REVIEW exception covering all snapshot sources is required!",
    )

@app.post(f"{settings.api_prefix}/snapshots", response_model=SnapshotRead, status_code=status.HTTP_201_CREATED,)
def create_snapshot(
    payload: SnapshotCreate,
    _actor: Actor = Depends(get_current_actor),
    db: Session = Depends(get_db),
):
    availability = func.coalesce(
        MarketObservation.available_at,
        MarketObservation.first_seen_time,
        MarketObservation.retrieved_at,
    )
    statement = (
        select(MarketObservation, availability.label("availability_time"))
        .join(DataSource, DataSource.source_id == MarketObservation.source_id)
        .where(
            MarketObservation.record_status == RecordStatus.VALIDATED.value,
            DataSource.status == SourceStatus.APPROVED.value,
            DataSource.analytics_allowed.is_(True),
            MarketObservation.observation_time <= payload.snapshot_time,
            availability <= payload.cutoff_time,
        )
        .order_by(MarketObservation.observation_time.asc(), MarketObservation.id.asc())
    )

    eligible = list(db.execute(statement).all())
    if not eligible:
        raise HTTPException(status_code=409, detail="no validated, analytics-approved observations available at the requested cutoff")
    
    governance = get_governance_state(db)
    eligible_source_ids = {observation.source_id for observation, _ in eligible}
    snapshot_exception = resolve_snapshot_exception(
        db,
        review_mode=governance.review_mode,
        source_ids=eligible_source_ids,
        now=datetime.now(timezone.utc),
    )
    
    snapshot_id = str(uuid4())
    snapshot = MarketSnapshot(
        id=snapshot_id, snapshot_time=payload.snapshot_time, cutoff_time=payload.cutoff_time,
        status="LOCKED", review_mode=governance.review_mode,
        exception_id=snapshot_exception.exception_id if snapshot_exception else None,
        flags=[], observation_count=len(eligible), created_at=datetime.now(timezone.utc),
    )

    db.add(snapshot)
    for observation, available_time in eligible:
        db.add(SnapshotObservation(snapshot_id=snapshot_id, observation_id=observation.id, availability_time=available_time))
    _commit_or_raise(db, "failed to lock snapshot due to a constraint violation!")
    db.refresh(snapshot)
    return snapshot


@app.get(f"{settings.api_prefix}/snapshots", response_model=list[SnapshotRead])
def list_snapshots(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _actor: Actor = Depends(get_current_actor),
    db: Session = Depends(get_db),
):
    statement = select(MarketSnapshot).order_by(MarketSnapshot.snapshot_time.desc()).limit(limit).offset(offset)
    return list(db.scalars(statement).all())


@app.post(f"{settings.api_prefix}/forecasts", response_model=ForecastRead, status_code=201)
def create_forecast(
    payload: ForecastCreate,
    _actor: Actor = Depends(get_current_actor),
    db: Session = Depends(get_db),
):
    if payload.target_code == ForecastTargetCode.XAU_USD_REFERENCE:
        raise HTTPException(status_code=422, detail="XAU_USD_REFERENCE is a premium input, not an approved forecast target",)
    snapshot = db.get(MarketSnapshot, str(payload.snapshot_id))
    if snapshot is None:
        raise HTTPException(status_code=404, detail="snapshot not found")
    if snapshot.status != "LOCKED":
        raise HTTPException(status_code=409, detail="forecast requires a locked snapshot")
    origin_time = as_utc(snapshot.snapshot_time)
    target_time = origin_time + timedelta(days=payload.horizon_days)
    forecast = ForecastRecord(
        id=str(uuid4()), snapshot_id=snapshot.id, target_code=payload.target_code.value,
        provider=payload.provider, market=payload.market.value, instrument=payload.instrument,
        quote_type=payload.quote_type.value, currency=payload.currency, unit=payload.unit,
        horizon_days=payload.horizon_days, horizon_convention="CALENDAR_DAYS",
        origin_time=origin_time, target_time=target_time, model_name=payload.model_name,
        model_version=payload.model_version, review_mode=snapshot.review_mode, point_forecast=payload.point_forecast,
        lower_quantile=payload.lower_quantile, upper_quantile=payload.upper_quantile,
        created_at=datetime.now(timezone.utc),
    )
    db.add(forecast)
    _commit_or_raise(db, "forecast violates database constraints!")
    db.refresh(forecast)
    return forecast


@app.get(f"{settings.api_prefix}/forecasts", response_model=list[ForecastRead])
def list_forecasts(
    target_code: str | None = Query(default=None, max_length=50),
    provider: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _actor: Actor = Depends(get_current_actor),
    db: Session = Depends(get_db),
):
    statement = select(ForecastRecord, MarketSnapshot.status).join(
        MarketSnapshot, MarketSnapshot.id == ForecastRecord.snapshot_id
    )
    if target_code:
        statement = statement.where(ForecastRecord.target_code == target_code)
    if provider:
        statement = statement.where(ForecastRecord.provider == provider)
    statement = statement.order_by(ForecastRecord.created_at.desc()).limit(limit).offset(offset)
    rows = db.execute(statement).all()
    results = []
    for forecast, snapshot_status in rows:
        item = ForecastRead.model_validate(forecast).model_dump()
        item["snapshot_flagged"] = snapshot_status == "FLAGGED"
        results.append(item)
    return results
