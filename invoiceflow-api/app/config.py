from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "InvoiceFlow API"
    app_version: str = "1.0.0"
    debug: bool = False
    environment: str = "local"

    database_url: str = "sqlite:///./invoice_api.db"

    secret_key: str = Field(default="change-this-secret-in-production")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    upload_dir: str = "storage/uploads"
    generated_pdf_dir: str = "storage/generated_pdfs"
    max_upload_mb: int = 10

    cors_allowed_origins: str = "*"

    def ensure_storage_directories(self) -> None:
        Path(self.upload_dir).mkdir(parents=True, exist_ok=True)
        Path(self.generated_pdf_dir).mkdir(parents=True, exist_ok=True)

    @property
    def cors_origins(self) -> list[str]:
        if self.cors_allowed_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_storage_directories()
    return settings
