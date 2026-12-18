
from sqlalchemy import inspect, text

from goldai.db import Base, get_engine
from goldai import models  


def additive_columns_for(dialect: str) -> dict[str, dict[str, str]]:
    timestamp_type = "TIMESTAMP WITH TIME ZONE" if dialect == "postgresql" else "DATETIME"
    json_type = "JSON NOT NULL DEFAULT '[]'::json" if dialect == "postgresql" else "JSON NOT NULL DEFAULT '[]'"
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


def upgrade() -> None:
    engine = get_engine()
    Base.metadata.create_all(bind=engine)

    with engine.begin() as connection:
        dialect = connection.dialect.name
        if dialect == "sqlite":
            connection.execute(text("""
                CREATE TRIGGER IF NOT EXISTS trg_approval_records_no_update
                BEFORE UPDATE ON approval_records
                BEGIN SELECT RAISE(ABORT, 'approval_records are append-only'); END;
            """))
            connection.execute(text("""
                CREATE TRIGGER IF NOT EXISTS trg_approval_records_no_delete
                BEFORE DELETE ON approval_records
                BEGIN SELECT RAISE(ABORT, 'approval_records are append-only'); END;
            """))
        elif dialect == "postgresql":
            connection.execute(text("""
                CREATE OR REPLACE FUNCTION goldai_prevent_approval_mutation()
                RETURNS trigger AS $$ BEGIN
                    RAISE EXCEPTION 'approval_records are append-only';
                END; $$ LANGUAGE plpgsql;
            """))
            connection.execute(text("DROP TRIGGER IF EXISTS trg_approval_records_no_update ON approval_records"))
            connection.execute(text("DROP TRIGGER IF EXISTS trg_approval_records_no_delete ON approval_records"))
            connection.execute(text("""
                CREATE TRIGGER trg_approval_records_no_update BEFORE UPDATE ON approval_records
                FOR EACH ROW EXECUTE FUNCTION goldai_prevent_approval_mutation();
            """))
            connection.execute(text("""
                CREATE TRIGGER trg_approval_records_no_delete BEFORE DELETE ON approval_records
                FOR EACH ROW EXECUTE FUNCTION goldai_prevent_approval_mutation();
            """))
        else:
            raise RuntimeError(f"Unsupported migration dialect: {dialect}")
        
if __name__ == "__main__":
    upgrade()
    print("GoldAI schema initialization completed.")