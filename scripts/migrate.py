

from sqlalchemy import inspect, text

from goldai.db import Base, get_engine
from goldai import models


def additive_columns_for(dialect: str) -> dict[str, dict[str, str]]:
    timestamp_type = ("TIMESTAMP WITH TIME ZONE" if dialect == "postgresql" else "DATETIME")
    json_type = ("JSON NOT NULL DEFAULT '[]'::json" if dialect == "postgresql" else "JSON NOT NULL DEFAULT '[]'")

    return {
        "data_sources": {
            "created_by": "VARCHAR(255) NOT NULL DEFAULT 'legacy-unknown'",
        },
        "market_observations": {
            "reviewed_at": f"{timestamp_type} NULL",
            "reviewed_by": "VARCHAR(255) NULL",
            "review_note": "TEXT NULL",
            "ingested_by": "VARCHAR(255) NOT NULL DEFAULT 'legacy-unknown'",
            "corroboration_ref": "TEXT NULL",
            "content_hash": "VARCHAR(64) NULL",
            "revision_of_id": (
                "VARCHAR(36) NULL "
                "REFERENCES market_observations(id) ON DELETE RESTRICT"
            ),
            "ingestion_batch_id": (
                "VARCHAR(36) NULL "
                "REFERENCES ingestion_batches(id) ON DELETE RESTRICT"
            ),
        },
        "market_snapshots": {
            "review_mode": "VARCHAR(30) NOT NULL DEFAULT 'DUAL_CONTROL'",
            "exception_id": "VARCHAR(36) NULL",
            "flags": json_type,
        },
        "forecast_records": {
            "review_mode": "VARCHAR(30) NOT NULL DEFAULT 'DUAL_CONTROL'",
        },
    }


def add_missing_columns(connection, dialect: str) -> None:
    inspector = inspect(connection)
    existing_tables = set(inspector.get_table_names())

    for table_name, columns in additive_columns_for(dialect).items():
        if table_name not in existing_tables:
            continue

        existing_columns = {column["name"]
            for column in inspector.get_columns(table_name)
        }
        for column_name, definition in columns.items():
            if column_name in existing_columns:
                continue
            connection.execute(
                text(
                    f"ALTER TABLE {table_name} "
                    f"ADD COLUMN {column_name} {definition}"
                )
            )
            existing_columns.add(column_name)


def create_observation_indexes(connection) -> None:
    connection.execute(
        text("DROP INDEX IF EXISTS uk_obs_source_content_hash")
    )

    connection.execute(text("""
        CREATE INDEX IF NOT EXISTS idx_obs_source_content_hash
        ON market_observations(source_id, content_hash)
    """))


def create_sqlite_triggers(connection) -> None:
    connection.execute(text("""
        CREATE TRIGGER IF NOT EXISTS trg_approval_records_no_update
        BEFORE UPDATE ON approval_records
        BEGIN
            SELECT RAISE(ABORT, 'approval_records are append-only');
        END;
    """))

    connection.execute(text("""
        CREATE TRIGGER IF NOT EXISTS trg_approval_records_no_delete
        BEFORE DELETE ON approval_records
        BEGIN
            SELECT RAISE(ABORT, 'approval_records are append-only');
        END;
    """))


def create_postgresql_triggers(connection) -> None:
    connection.execute(text("""
        CREATE OR REPLACE FUNCTION prevent_approval_mutation()
        RETURNS trigger AS $$
        BEGIN
            RAISE EXCEPTION 'approval_records are append-only';
        END;
        $$ LANGUAGE plpgsql;
    """))

    connection.execute(text("""
        DROP TRIGGER IF EXISTS trg_approval_records_no_update
        ON approval_records
    """))

    connection.execute(text("""
        DROP TRIGGER IF EXISTS trg_approval_records_no_delete
        ON approval_records
    """))

    connection.execute(text("""
        CREATE TRIGGER trg_approval_records_no_update
        BEFORE UPDATE ON approval_records
        FOR EACH ROW
        EXECUTE FUNCTION prevent_approval_mutation();
    """))

    connection.execute(text("""
        CREATE TRIGGER trg_approval_records_no_delete
        BEFORE DELETE ON approval_records
        FOR EACH ROW
        EXECUTE FUNCTION prevent_approval_mutation();
    """))


def upgrade() -> None:
    engine = get_engine()
    dialect = engine.dialect.name

    if dialect not in {"sqlite", "postgresql"}:
        raise RuntimeError(
            f"Unsupported migration dialect: {dialect}"
        )

    Base.metadata.create_all(bind=engine)

    with engine.begin() as connection:
        add_missing_columns(connection, dialect)

    with engine.begin() as connection:
        create_observation_indexes(connection)

        if dialect == "sqlite":
            create_sqlite_triggers(connection)

        elif dialect == "postgresql":
            create_postgresql_triggers(connection)


if __name__ == "__main__":
    upgrade()
    print("GoldAI schema initialization completed.")
