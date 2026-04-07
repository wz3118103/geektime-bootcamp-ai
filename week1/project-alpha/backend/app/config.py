from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment / .env."""

    DATABASE_URL: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/projectalpha",
        description="Async/sync SQLAlchemy URL for PostgreSQL",
    )

    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "Project Alpha"

    ALLOWED_ORIGINS: List[str] = ["http://localhost:5173"]

    ENVIRONMENT: str = "development"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
