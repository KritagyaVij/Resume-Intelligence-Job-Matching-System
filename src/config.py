"""Central configuration for paths, database connection, and privacy settings."""

from pathlib import Path
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: str = Field(default="development")
    database_url: Optional[str] = Field(default=None)
    max_upload_size_mb: int = Field(default=5, ge=1, le=50)
    privacy_redact_pii: bool = Field(default=True)

    # Canonical repository directories (mandated by project architecture)
    data_raw_dir: Path = PROJECT_ROOT / "data" / "raw"
    data_interim_dir: Path = PROJECT_ROOT / "data" / "interim"
    data_processed_dir: Path = PROJECT_ROOT / "data" / "processed"
    reports_figures_dir: Path = PROJECT_ROOT / "reports" / "figures"

    @property
    def effective_database_url(self) -> str:
        """Return configured PostgreSQL URL or automatic SQLite fallback for local runs."""
        if self.database_url and self.database_url.strip():
            return self.database_url.strip()
        default_sqlite_path = self.data_interim_dir / "resume_intelligence.db"
        return f"sqlite:///{default_sqlite_path}"


settings = Settings()
