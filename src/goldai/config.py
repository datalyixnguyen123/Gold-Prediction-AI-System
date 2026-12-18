
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "GoldAI"
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    database_url: str = "postgresql+psycopg://goldai:CHANGE_ME@localhost:5432/goldai"
    auto_create_schema: bool = True
    oidc_issuer: str | None = None
    oidc_audience: str | None = None
    oidc_jwks_url: str | None = None
    oidc_algorithms: str = "RS256"
    oidc_roles_claim: str = "roles"
    oidc_subject_claim: str = "sub"
    oidc_azp_claim: str | None = "azp"
    oidc_expected_azp: str | None = None
    oidc_clock_skew_seconds: int = 30
    
    default_review_mode: str = "SOLO_REVIEWED"
    solo_review_min_delay_hours: int = 24
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()

