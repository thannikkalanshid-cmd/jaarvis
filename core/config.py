"""Typed, environment-based runtime configuration."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import AliasChoices, Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    """Validated settings loaded from environment variables and `.env`."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        env_prefix="JARVIS_",
        extra="ignore",
    )

    app_name: str = "Jarvis Desktop Assistant"
    environment: Literal["development", "test", "production"] = "development"
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    log_level: str = "INFO"
    log_dir: Path = PROJECT_ROOT / "logs"
    memory_database_path: Path = PROJECT_ROOT / "data" / "jarvis.db"
    ai_provider: Literal["openai", "ollama"] = Field(
        default="ollama",
        validation_alias=AliasChoices("AI_PROVIDER", "JARVIS_AI_PROVIDER"),
    )
    openai_api_key: SecretStr | None = Field(
        default=None,
        validation_alias=AliasChoices("OPENAI_API_KEY", "JARVIS_OPENAI_API_KEY"),
    )
    model_name: str = Field(
        default="llama3.2",
        validation_alias=AliasChoices("MODEL_NAME", "JARVIS_MODEL_NAME"),
    )
    ollama_url: str = Field(
        default="http://127.0.0.1:11434",
        validation_alias=AliasChoices("OLLAMA_URL", "JARVIS_OLLAMA_URL"),
    )
    temperature: float = Field(
        default=0.2,
        ge=0.0,
        le=2.0,
        validation_alias=AliasChoices("TEMPERATURE", "JARVIS_TEMPERATURE"),
    )
    ai_timeout_seconds: float = Field(default=30.0, gt=0.0)
    wake_word: str = Field(
        default="hey jarvis",
        validation_alias=AliasChoices("WAKE_WORD", "JARVIS_WAKE_WORD"),
    )
    continuous_mode: bool = Field(
        default=True,
        validation_alias=AliasChoices("CONTINUOUS_MODE", "JARVIS_CONTINUOUS_MODE"),
    )
    sleep_timeout_seconds: int = Field(
        default=300,
        ge=1,
        validation_alias=AliasChoices("SLEEP_TIMEOUT", "JARVIS_SLEEP_TIMEOUT"),
    )

    @field_validator("log_dir", "memory_database_path")
    @classmethod
    def resolve_project_path(cls, value: Path) -> Path:
        """Resolve relative application paths from the project root."""
        return value if value.is_absolute() else PROJECT_ROOT / value


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide validated settings instance."""
    return Settings()
