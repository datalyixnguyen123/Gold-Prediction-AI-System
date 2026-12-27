
import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError

from scripts import migrate


def test_migration_creates_schema_and_append_only_triggers(monkeypatch):
    test_engine = create_engine("sqlite://")
    monkeypatch.setattr(migrate, "get_engine", lambda: test_engine)

    migrate.upgrade()
    migrate.upgrade()  
    inspector = inspect(test_engine)
    tables = set(inspector.get_table_names())
    
    assert {
        "data_sources",
        "market_observations",
        "ingestion_batches",
        "market_snapshots",
        "snapshot_observations",
        "forecast_records",
        "approval_records",
        "exception_records",
        "governance_state",
    }.issubset(tables)

    assert "created_by" in {column["name"] for column in inspector.get_columns("data_sources")}
    
    observation_columns = {column["name"] for column in inspector.get_columns("market_observations")}
    assert {"ingested_by", "reviewed_at", "review_note"}.issubset(observation_columns)
    
    snapshot_columns = {column["name"] for column in inspector.get_columns("market_snapshots")}
    assert {"review_mode", "flags", "exception_id"}.issubset(snapshot_columns)

    observation_columns = {
        column["name"]
        for column in inspector.get_columns("market_observations")
    }
    assert {
        "ingested_by",
        "reviewed_at",
        "review_note",
        "content_hash",
        "revision_of_id",
    }.issubset(observation_columns)

    indexes = inspector.get_indexes("market_observations")
    assert any(
        index["name"] == "idx_obs_source_content_hash"
        and not index["unique"]
        for index in indexes
    )

    with test_engine.begin() as connection:
        connection.execute(text("""
            INSERT INTO approval_records
            (id, action, target_type, target_id, actor_id, actor_role, acted_at, rationale,
             self_review_check)
            VALUES ('audit-1', 'APPROVE', 'SOURCE', 'S1', 'user-1', 'source_compliance_owner',
                    CURRENT_TIMESTAMP, 'Migration trigger test', 'NOT_APPLICABLE')
        """))
    with pytest.raises(IntegrityError):
        with test_engine.begin() as connection:
            connection.execute(text("UPDATE approval_records SET rationale='changed' WHERE id='audit-1'"))
    with pytest.raises(IntegrityError):
        with test_engine.begin() as connection:
            connection.execute(text("DELETE FROM approval_records WHERE id='audit-1'"))
    test_engine.dispose()


def test_postgresql_migration_uses_postgresql_native_types():
    columns = migrate.additive_columns_for("postgresql")
    assert columns["market_observations"]["reviewed_at"] == "TIMESTAMP WITH TIME ZONE NULL"
    assert "::json" in columns["market_snapshots"]["flags"]
    assert "DATETIME" not in str(columns)


def test_sqlite_migration_keeps_sqlite_compatible_types():
    columns = migrate.additive_columns_for("sqlite")
    assert columns["market_observations"]["reviewed_at"] == "DATETIME NULL"
    assert columns["market_snapshots"]["flags"] == "JSON NOT NULL DEFAULT '[]'"