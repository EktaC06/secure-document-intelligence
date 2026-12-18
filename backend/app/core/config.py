from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, SecretStr

BASE_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):

    app_name: str = "Secure Document Intelligence API"
    app_version: str = "1.0.0"
    debug: bool = False

    # Document upload configuration
    max_upload_size_mb: int = Field(
        default=10,
        ge=1,
        le=100
    )

    storage_dir: Path = BASE_DIR / "storage"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # PostgreSQL configuration
    db_user: str = "postgres"
    db_password: SecretStr
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "secure_document_db"
@lru_cache
def get_settings() -> Settings:
    return Settings()
