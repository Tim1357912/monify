from typing import List, Optional
from pydantic import Field, AliasChoices
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App metadata
    PROJECT_NAME: str = Field(
        default="Family Finance API",
        validation_alias=AliasChoices("PROJECT_NAME", "project_name", "APP_NAME", "app_name"),
    )
    VERSION: str = Field(
        default="0.1.0",
        validation_alias=AliasChoices("VERSION", "app_version"),
    )
    API_V1_STR: str = Field(
        default="/api/v1",
        validation_alias=AliasChoices("API_V1_STR", "api_v1_str", "API_PREFIX", "api_prefix"),
    )
    ENVIRONMENT: str = Field(
        default="development",
        validation_alias=AliasChoices("ENVIRONMENT", "environment", "ENV"),
    )

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = Field(
        default_factory=lambda: [
            "http://localhost",
            "http://127.0.0.1",
            "http://localhost:3000",
            "http://localhost:5173",
            "http://localhost:5500",
            "http://127.0.0.1:5500",
        ],
        validation_alias=AliasChoices("BACKEND_CORS_ORIGINS", "CORS_ORIGINS"),
    )

    # Database
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./family_finance.db",
        validation_alias=AliasChoices("DATABASE_URL", "database_url"),
    )

    # Security
    SECRET_KEY: str = Field(
        default="your-secret-key-here",
        validation_alias=AliasChoices("SECRET_KEY", "JWT_SECRET_KEY", "jwt_secret_key"),
    )
    ALGORITHM: str = Field(
        default="HS256",
        validation_alias=AliasChoices("ALGORITHM", "JWT_ALGORITHM", "jwt_algorithm"),
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        validation_alias=AliasChoices("ACCESS_TOKEN_EXPIRE_MINUTES", "access_token_expire_minutes"),
    )

    # OpenAI
    OPENAI_API_KEY: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("OPENAI_API_KEY", "openai_api_key"),
    )

    # Free AI providers
    AI_PROVIDER: str = Field(
        default="auto",  # auto -> try ollama -> hf -> openai -> fallback
        validation_alias=AliasChoices("AI_PROVIDER", "ai_provider"),
    )
    HF_API_TOKEN: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("HF_API_TOKEN", "huggingface_api_token", "hugging_face_api_token"),
    )
    OLLAMA_HOST: str = Field(
        default="http://localhost:11434",
        validation_alias=AliasChoices("OLLAMA_HOST", "ollama_host"),
    )
    OLLAMA_MODEL: str = Field(
        default="llama3.1:8b",
        validation_alias=AliasChoices("OLLAMA_MODEL", "ollama_model"),
    )

    # Redis (optional)
    REDIS_URL: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("REDIS_URL", "redis_url"),
    )

    # pydantic-settings v2 config
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # ignore unknown/legacy keys to avoid startup failures
    )


settings = Settings()