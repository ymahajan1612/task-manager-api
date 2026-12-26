from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator
from typing import Literal

class Settings(BaseSettings):
    secret_key: str = Field(min_length=32)
    database_url: str = Field(min_length=1)
    access_token_expire_minutes: int = Field(gt=0, default=30)
    log_level: Literal["DEBUG", "WARNING", "INFO", "ERROR", "CRITICAL"] = "INFO"

    @field_validator("database_url")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if value.startswith("postgresql://"):
            value = value.replace(
                "postgresql://",
                "postgresql+psycopg://",
                1
            )
        elif value.startswith("postgres://"):
            value = value.replace(
                "postgres://",
                "postgresql+psycopg://",
                1
            )
        return value


    model_config = SettingsConfigDict(
    env_file=".env",
    extra="ignore"
    )
    print(model_config)

settings = Settings()