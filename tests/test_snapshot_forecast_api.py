
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from goldai.auth import Actor, get_current_actor
from goldai.config import get_settings
from goldai.db import Base, get_db
from goldai.main import app
from goldai.models import ApprovalRecord, ExceptionRecord, MarketObservation

ALL_ROLES = frozenset({"source_compliance_owner", "market_data_steward", "project_owner"})


@pytest.fixture()
def client(monkeypatch):
    test_engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    TestingSession = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    actor = {"value": Actor(subject="analyst-1", roles=ALL_ROLES, token_id="test-token-1")}

    def override_actor():
        return actor["value"]

    settings = get_settings()
    monkeypatch.setattr(settings, "default_review_mode", "SOLO_REVIEWED")
    monkeypatch.setattr(settings, "solo_review_min_delay_hours", 24)
    monkeypatch.setattr(settings, "auto_create_schema", True)
    monkeypatch.setattr("goldai.main.get_engine", lambda: test_engine)
    monkeypatch.setattr("goldai.main.get_session_factory", lambda: TestingSession)

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_actor] = override_actor
    with TestClient(app) as test_client:
        test_client.actor_context = actor
        test_client.db_factory = TestingSession
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def set_actor(client, subject="analyst-1", roles=ALL_ROLES):
    client.actor_context["value"] = Actor(subject=subject, roles=frozenset(roles), token_id=f"tok-{subject}")


def register_approved_source(client):
    source = client.post(
        "/api/v1/sources",
        json={
            "source_id": "TEST-SJC",
            "provider": "SJC",
            "source_name": "Synthetic SJC test source",
            "base_url": "https://example.invalid/source",
            "markets": ["DOMESTIC"],
        },
    )
    assert source.status_code == 201, source.text
    reviewed = client.post(
        "/api/v1/sources/TEST-SJC/review",
        json={
            "status": "APPROVED",
            "terms_reference": "https://example.invalid/terms",
            "terms_reviewed_at": "2026-12-15T00:00:00Z",
            "ingestion_allowed": True,
            "analytics_allowed": True,
            "model_training_allowed": False,
            "redistribution_allowed": False,
            "rationale": "Synthetic test terms reviewed and approved",
        },
    )
    assert reviewed.status_code == 200, reviewed.text


def create_observation(client, *, retrieved_at, observation_time, value="82000000"):
    response = client.post(
        "/api/v1/observations",
        json={
            "source_id": "TEST-SJC",
            "provider": "SJC",
            "market": "DOMESTIC",
            "instrument": "SJC_GOLD_BAR",
            "observation_type": "PRICE",
            "quote_type": "BUY",
            "value": value,
            "currency": "VND",
            "unit": "VND/tael",
            "observation_time": observation_time,
            "retrieved_at": retrieved_at,
            "source_url": "https://example.invalid/quote",
            "raw_payload": {"synthetic": True},
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_exception(client):
    expiry = datetime.now(timezone.utc) + timedelta(days=90)
    response = client.post(
        "/api/v1/exceptions",
        json={
            "scope": "ALL_OBSERVATIONS",
            "rationale": "Single operator during controlled initial project stage",
            "expires_at": expiry.isoformat(),
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def backdate_observation(client, observation_id):
    db = client.db_factory()
    try:
        item = db.get(MarketObservation, observation_id)
        item.created_at = datetime.now(timezone.utc) - timedelta(days=2)
        db.commit()
    finally:
        db.close()


def test_api_requires_authentication_when_external_identity_not_overridden(client):
    previous = app.dependency_overrides.pop(get_current_actor, None)
    try:
        response = client.get("/api/v1/sources")
        assert response.status_code in {401, 503}
    finally:
        if previous is not None:
            app.dependency_overrides[get_current_actor] = previous


def test_source_review_requires_source_compliance_owner(client):
    register = client.post(
        "/api/v1/sources",
        json={
            "source_id": "NO-ROLE",
            "provider": "Provider",
            "source_name": "Test source",
            "base_url": "https://example.invalid",
            "markets": ["DOMESTIC"],
        },
    )
    assert register.status_code == 201
    set_actor(client, roles={"market_data_steward"})
    response = client.post(
        "/api/v1/sources/NO-ROLE/review",
        json={"status": "REJECTED", "rationale": "Rejected during role permission test"},
    )
    assert response.status_code == 403


def test_self_review_requires_active_exception_and_24_hour_delay(client):
    register_approved_source(client)
    observation = create_observation(
        client, retrieved_at="2026-12-15T09:00:00Z", observation_time="2026-12-15T08:55:00Z"
    )
    create_exception(client)
    review = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={"status": "VALIDATED", "review_note": "Synthetic self-review", "single_source": True},
    )
    assert review.status_code == 409
    backdate_observation(client, observation["id"])
    review = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={"status": "VALIDATED", "review_note": "Synthetic self-review", "single_source": True},
    )
    assert review.status_code == 200, review.text
    assert review.json()["reviewed_by"] == "analyst-1"
    assert review.json()["corroboration_ref"] == "SINGLE_SOURCE"

    db = client.db_factory()
    try:
        audit = db.scalars(select(ApprovalRecord).where(ApprovalRecord.target_id == observation["id"])).one()
        assert audit.actor_id == "analyst-1"
        assert audit.self_review_check == "EXCEPTION_APPLIED"
        assert audit.review_mode == "SOLO_REVIEWED"
    finally:
        db.close()


def test_self_review_requires_explicit_single_source_or_corroboration(client):
    register_approved_source(client)
    observation = create_observation(
        client, retrieved_at="2026-12-15T09:00:00Z", observation_time="2026-12-15T08:55:00Z"
    )
    create_exception(client)
    backdate_observation(client, observation["id"])
    response = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={"status": "VALIDATED", "review_note": "No corroboration provided"},
    )
    assert response.status_code == 422


def test_dual_control_rejects_ingester_reviewing_own_observation(client):
    register_approved_source(client)
    observation = create_observation(
        client, retrieved_at="2026-12-15T09:00:00Z", observation_time="2026-12-15T08:55:00Z"
    )
    response = client.post(
        "/api/v1/governance/review-mode",
        json={"review_mode": "DUAL_CONTROL", "rationale": "Enable independent review for test"},
    )
    assert response.status_code == 200
    backdate_observation(client, observation["id"])
    response = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={"status": "VALIDATED", "review_note": "Self-review should fail", "single_source": True},
    )
    assert response.status_code == 403


def test_exception_cannot_exceed_90_days(client):
    response = client.post(
        "/api/v1/exceptions",
        json={
            "scope": "ALL_OBSERVATIONS",
            "rationale": "Testing the maximum exception duration",
            "expires_at": (datetime.now(timezone.utc) + timedelta(days=91)).isoformat(),
        },
    )
    assert response.status_code == 422


def test_audit_endpoint_returns_actor_and_action(client):
    register_approved_source(client)
    response = client.get("/api/v1/audit/SOURCE/TEST-SJC")
    assert response.status_code == 200
    entries = response.json()
    assert len(entries) == 1
    assert entries[0]["actor_id"] == "analyst-1"
    assert entries[0]["actor_role"] == "source_compliance_owner"
    assert entries[0]["action"] == "APPROVE"


def test_snapshot_uses_only_validated_analytics_approved_point_in_time_data(client):
    register_approved_source(client)
    observation = create_observation(
        client, retrieved_at="2026-12-15T09:00:00Z", observation_time="2026-12-15T08:55:00Z"
    )
    create_exception(client)
    backdate_observation(client, observation["id"])
    review = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={"status": "VALIDATED", "review_note": "Synthetic reviewed observation", "single_source": True},
    )
    assert review.status_code == 200, review.text
    snapshot = client.post(
        "/api/v1/snapshots",
        json={"snapshot_time": "2026-12-15T10:00:00Z", "cutoff_time": "2026-12-15T10:00:00Z"},
    )
    assert snapshot.status_code == 201, snapshot.text
    assert snapshot.json()["status"] == "LOCKED"
    assert snapshot.json()["review_mode"] == "SOLO_REVIEWED"
    assert snapshot.json()["exception_id"]
    assert snapshot.json()["observation_count"] == 1


def test_snapshot_rejects_when_no_eligible_observations(client):
    register_approved_source(client)
    response = client.post(
        "/api/v1/snapshots",
        json={"snapshot_time": "2026-12-15T10:00:00Z", "cutoff_time": "2026-12-15T10:00:00Z"},
    )
    assert response.status_code == 409


def test_forecast_origin_and_target_time_follow_locked_snapshot_calendar_days(client):
    register_approved_source(client)
    observation = create_observation(
        client, retrieved_at="2026-12-15T09:00:00Z", observation_time="2026-12-15T08:55:00Z"
    )
    create_exception(client)
    backdate_observation(client, observation["id"])
    review = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={"status": "VALIDATED", "review_note": "Synthetic reviewed observation", "single_source": True},
    )
    assert review.status_code == 200
    snapshot_response = client.post(
        "/api/v1/snapshots",
        json={"snapshot_time": "2026-12-15T10:00:00Z", "cutoff_time": "2026-12-15T10:00:00Z"},
    )
    assert snapshot_response.status_code == 201, snapshot_response.text
    snapshot_id = snapshot_response.json()["id"]
    forecast = client.post(
        "/api/v1/forecasts",
        json={
            "snapshot_id": snapshot_id,
            "target_code": "SJC_GOLD_BAR_BUY",
            "provider": "SJC",
            "market": "DOMESTIC",
            "instrument": "SJC_GOLD_BAR",
            "quote_type": "BUY",
            "currency": "VND",
            "unit": "VND/tael",
            "horizon_days": 7,
            "model_name": "test-baseline",
            "model_version": "0.0-test",
            "point_forecast": "82500000",
        },
    )
    assert forecast.status_code == 201, forecast.text
    body = forecast.json()
    assert body["origin_time"].startswith("2026-12-15T10:00:00")
    assert body["target_time"].startswith("2026-12-22T10:00:00")
    assert body["horizon_convention"] == "CALENDAR_DAYS"


def test_forecast_requires_existing_snapshot(client):
    response = client.post(
        "/api/v1/forecasts",
        json={
            "snapshot_id": "00000000-0000-0000-0000-000000000099",
            "target_code": "SJC_GOLD_BAR_BUY",
            "provider": "SJC",
            "market": "DOMESTIC",
            "instrument": "SJC_GOLD_BAR",
            "quote_type": "BUY",
            "currency": "VND",
            "unit": "VND/tael",
            "horizon_days": 7,
            "model_name": "test-baseline",
            "model_version": "0.0-test",
            "point_forecast": "82500000",
        },
    )
    assert response.status_code == 404


def test_forecast_rejects_xau_usd_reference_target(client):
    response = client.post(
        "/api/v1/forecasts",
        json={
            "snapshot_id": "00000000-0000-0000-0000-000000000099",
            "target_code": "XAU_USD_REFERENCE",
            "provider": "reference-provider",
            "market": "INTERNATIONAL",
            "instrument": "XAUUSD",
            "quote_type": "REFERENCE",
            "currency": "USD",
            "unit": "USD/troy_oz",
            "horizon_days": 7,
            "model_name": "test-baseline",
            "model_version": "0.0-test",
            "point_forecast": "2650",
        },
    )
    assert response.status_code == 422


def test_client_cannot_spoof_reviewer_identity_in_request_body(client):
    register_approved_source(client)
    observation = create_observation(
        client, retrieved_at="2026-12-15T09:00:00Z", observation_time="2026-12-15T08:55:00Z"
    )
    create_exception(client)
    backdate_observation(client, observation["id"])
    response = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={
            "status": "VALIDATED",
            "review_note": "Spoofing attempt should fail",
            "single_source": True,
            "reviewed_by": "pretend-admin",
        },
    )
    assert response.status_code == 422


def test_self_review_accepts_corroboration_reference(client):
    register_approved_source(client)
    observation = create_observation(
        client, retrieved_at="2026-12-15T09:00:00Z", observation_time="2026-12-15T08:55:00Z"
    )
    create_exception(client)
    backdate_observation(client, observation["id"])
    response = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={
            "status": "VALIDATED",
            "review_note": "Independent corroboration attached",
            "corroboration_ref": "https://example.invalid/second-source",
        },
    )
    assert response.status_code == 200, response.text
    assert response.json()["corroboration_ref"] == "https://example.invalid/second-source"


def test_self_review_without_active_exception_is_rejected(client):
    register_approved_source(client)
    observation = create_observation(
        client, retrieved_at="2026-12-15T09:00:00Z", observation_time="2026-12-15T08:55:00Z"
    )
    backdate_observation(client, observation["id"])
    response = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={"status": "VALIDATED", "review_note": "No active exception", "single_source": True},
    )
    assert response.status_code == 409


def test_expired_exception_does_not_authorize_self_review(client):
    register_approved_source(client)
    observation = create_observation(
        client, retrieved_at="2026-12-15T09:00:00Z", observation_time="2026-12-15T08:55:00Z"
    )
    exception = create_exception(client)
    db = client.db_factory()
    try:
        item = db.get(ExceptionRecord, exception["exception_id"])
        item.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
        db.commit()
    finally:
        db.close()
    backdate_observation(client, observation["id"])
    response = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={"status": "VALIDATED", "review_note": "Expired exception", "single_source": True},
    )
    assert response.status_code == 409


def test_only_project_owner_can_create_exception_or_change_mode(client):
    set_actor(client, roles={"source_compliance_owner"})
    exception = client.post(
        "/api/v1/exceptions",
        json={"scope": "ALL_OBSERVATIONS", "rationale": "Unauthorized exception request"},
    )
    assert exception.status_code == 403
    mode = client.post(
        "/api/v1/governance/review-mode",
        json={"review_mode": "DUAL_CONTROL", "rationale": "Unauthorized mode change"},
    )
    assert mode.status_code == 403


def test_revoking_observation_flags_locked_snapshots_without_changing_membership(client):
    register_approved_source(client)
    observation = create_observation(
        client, retrieved_at="2026-12-15T09:00:00Z", observation_time="2026-12-15T08:55:00Z"
    )
    create_exception(client)
    backdate_observation(client, observation["id"])
    review = client.post(
        f"/api/v1/observations/{observation['id']}/review",
        json={"status": "VALIDATED", "review_note": "Validated synthetic test data", "single_source": True},
    )
    assert review.status_code == 200
    snapshot_response = client.post(
        "/api/v1/snapshots",
        json={"snapshot_time": "2026-12-15T10:00:00Z", "cutoff_time": "2026-12-15T10:00:00Z"},
    )
    assert snapshot_response.status_code == 201, snapshot_response.text
    snapshot_id = snapshot_response.json()["id"]
    forecast_response = client.post(
        "/api/v1/forecasts",
        json={
            "snapshot_id": snapshot_id,
            "target_code": "SJC_GOLD_BAR_BUY",
            "provider": "SJC",
            "market": "DOMESTIC",
            "instrument": "SJC_GOLD_BAR",
            "quote_type": "BUY",
            "currency": "VND",
            "unit": "VND/tael",
            "horizon_days": 7,
            "model_name": "test-baseline",
            "model_version": "0.0-test",
            "point_forecast": "82500000",
        },
    )
    assert forecast_response.status_code == 201, forecast_response.text

    revoked = client.post(
        f"/api/v1/observations/{observation['id']}/revoke",
        json={"rationale": "Source later corrected the originally published quote"},
    )
    assert revoked.status_code == 200, revoked.text
    assert revoked.json()["record_status"] == "REVOKED"

    snapshots = client.get("/api/v1/snapshots")
    assert snapshots.status_code == 200
    snapshot = next(item for item in snapshots.json() if item["id"] == snapshot_id)
    assert snapshot["status"] == "FLAGGED"
    assert f"OBSERVATION_REVOKED:{observation['id']}" in snapshot["flags"]

    audit = client.get(f"/api/v1/audit/OBSERVATION/{observation['id']}")
    assert audit.status_code == 200
    assert [item["action"] for item in audit.json()] == ["APPROVE", "REVOKE"]
    forecast_list = client.get("/api/v1/forecasts")
    assert forecast_list.status_code == 200
    assert forecast_list.json()[0]["snapshot_flagged"] is True