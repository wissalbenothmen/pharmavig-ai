from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import List


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://pharmavigai:pharmavigai@localhost:5432/pharmavigai"

    # SECRET_KEY must be provided via environment variable — no insecure default
    SECRET_KEY: str

    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4.1-mini-2025-04-14"

    # DeepInfra Whisper Large v3 — Phase A per portfolio PDF spec.
    DEEPINFRA_API_KEY: str = ""
    DEEPINFRA_BASE_URL: str = "https://api.deepinfra.com/v1/openai"
    WHISPER_MODEL: str = "openai/whisper-large-v3"
    MOCK_WHISPER: bool = False

    # CORS — supply a comma-separated list via env var ALLOWED_ORIGINS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    # Upload size limit (default 10 MB)
    MAX_UPLOAD_SIZE_BYTES: int = 10 * 1024 * 1024

    @field_validator("SECRET_KEY")
    @classmethod
    def secret_key_must_not_be_default(cls, v: str) -> str:
        insecure_defaults = {
            "pharmavigai-secret-key-2024-enterprise",
            "secret",
            "changeme",
        }
        if v in insecure_defaults:
            raise ValueError(
                "SECRET_KEY must be set to a secure random value via the SECRET_KEY environment variable. "
                "The default placeholder is not acceptable in any environment."
            )
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long.")
        return v

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
