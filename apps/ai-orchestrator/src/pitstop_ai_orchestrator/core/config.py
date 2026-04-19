from functools import lru_cache

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="ORCH_")
    service_name: str = "pitstop-ai-orchestrator"
    environment: str = "development"
    pitstop_base_url: str = Field(
        default="http://localhost:8000/v1",
        validation_alias=AliasChoices("PITSTOP_API_BASE_URL", "ORCH_PITSTOP_BASE_URL"),
    )
    pitstop_mode: str = Field(
        default="mock",
        validation_alias=AliasChoices("PITSTOP_MODE", "ORCH_PITSTOP_MODE"),
    )
    pitstop_access_token: str | None = Field(
        default=None,
        validation_alias=AliasChoices("PITSTOP_ACCESS_TOKEN", "ORCH_PITSTOP_ACCESS_TOKEN"),
    )
    pitstop_mock_data_dir: str = Field(
        default="fixtures/pitstop",
        validation_alias=AliasChoices("PITSTOP_MOCK_DATA_DIR", "ORCH_PITSTOP_MOCK_DATA_DIR"),
    )
    database_url: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/ai-pitstop",
        validation_alias=AliasChoices("DATABASE_URL", "ORCH_DATABASE_URL"),
    )
    db_schema: str = Field(
        default="public",
        validation_alias=AliasChoices("DB_SCHEMA", "ORCH_DB_SCHEMA"),
    )
    request_timeout_seconds: int = 15
    default_role: str = "operator"


@lru_cache
def get_settings() -> Settings:
    return Settings()
