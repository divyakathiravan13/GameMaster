"""
config.py — Application configuration

Loads settings from environment variables / .env file using pydantic-settings.

WHY PYDANTIC SETTINGS?
- Validates that required variables are present at startup (not at request time)
- Type-coerces strings like "true" -> bool, "8000" -> int
- Provides a single source of truth for all configuration
- Never requires scattered os.getenv() calls throughout the code
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Priority order (highest first):
    1. Actual environment variables
    2. .env file
    3. Default values defined here
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # ignore unknown env vars
    )

    # --------------------------------------------------------
    # LLM Configuration
    # --------------------------------------------------------
    anthropic_api_key: str = Field(
        default="",
        description="Anthropic API key — required from Stage 1 onward",
    )
    anthropic_model: str = Field(
        default="claude-sonnet-4-5",
        description="Claude model identifier",
    )

    # --------------------------------------------------------
    # Database Configuration
    # --------------------------------------------------------
    database_url: str = Field(
        default="sqlite:///./gamemaster.db",
        description="SQLAlchemy database URL",
    )

    # --------------------------------------------------------
    # Application Configuration
    # --------------------------------------------------------
    debug: bool = Field(
        default=True,
        description="Enable debug logging and verbose output",
    )
    environment: str = Field(
        default="development",
        description="Environment: development or production",
    )
    host: str = Field(default="127.0.0.1")
    port: int = Field(default=8000)

    # --------------------------------------------------------
    # CORS Configuration
    # --------------------------------------------------------
    frontend_url: str = Field(
        default="http://localhost:5173",
        description="Frontend URL for CORS allowed origins",
    )


# Single shared instance — import this everywhere instead of re-creating
settings = Settings()
