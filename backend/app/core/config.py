"""Application settings from environment."""
from pydantic import computed_field, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database (async PostgreSQL)
    # Format: postgresql+asyncpg://user:password@host:port/dbname
    # Azure: postgresql+asyncpg://user@servername:password@servername.postgres.database.azure.com:5432/dbname?sslmode=require
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/sentt"

    # JWT
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24  # 24 hours

    # CORS: env CORS_ORIGINS as comma-separated string (e.g. "http://localhost:3000,http://127.0.0.1:3000")
    cors_origins_raw: str = Field(
        default="http://localhost:3000",
        validation_alias="CORS_ORIGINS",
    )

    @computed_field
    @property
    def cors_origins(self) -> list[str]:
        return [x.strip() for x in self.cors_origins_raw.split(",") if x.strip()]

    # WhatsApp Cloud API (Meta) - base URL; per-company token/phone from Company model
    whatsapp_api_base_url: str = "https://graph.facebook.com/v18.0"

    # Local/demo: mock WhatsApp (no Meta credentials). Set to false for production.
    mock_whatsapp: bool = True

    # Throttle: delay in seconds between WhatsApp API calls in background send (NFR).
    whatsapp_send_delay_seconds: float = 0.3


_settings: Settings | None = None


def get_settings() -> Settings:
    """Return application settings (cached)."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
