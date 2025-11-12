"""
Application configuration using Pydantic Settings.
"""
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application Settings
    ENV: Literal["local", "dev", "staging", "prod"] = Field(default="local")
    DEBUG: bool = Field(default=False)
    API_V1_PREFIX: str = Field(default="/")
    LOG_LEVEL: str = Field(default="INFO")

    # Service Metadata
    SERVICE_NAME: str = Field(default="debate-arena")
    SERVICE_VERSION: str = Field(default="0.1.0")

    # Database Configuration
    DB_URL: str = Field(
        default="sqlite:///./debate_arena.db",
        description="Database connection URL",
    )

    # LLM Configuration
    LLM_PROVIDER: Literal["openai", "openrouter"] = Field(default="openai")
    LLM_API_KEY: str = Field(default="", description="API key for LLM provider")
    LLM_MODEL: str = Field(
        default="gpt-4-turbo-preview",
        description="Model name to use for LLM completions",
    )
    LLM_BASE_URL: str = Field(
        default="https://api.openai.com/v1",
        description="Base URL for LLM API",
    )

    @property
    def is_sqlite(self) -> bool:
        """Check if using SQLite database."""
        return self.DB_URL.startswith("sqlite")

    @property
    def is_postgres(self) -> bool:
        """Check if using PostgreSQL database."""
        return "postgresql" in self.DB_URL


# Global settings instance
settings = Settings()
