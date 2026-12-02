import os
import re
from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_database_url() -> str:
    if os.environ.get("VERCEL"):
        # Vercel’s filesystem is read-only except /tmp. Seed runs on each cold start.
        return "sqlite:////tmp/medidash.db"
    return "sqlite:///medidash.db"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "MediDash API"
    app_version: str = "1.0.0"
    environment: str = "demo"
    database_url: str = Field(default_factory=_default_database_url)
    cors_origin_regex: str = r"https://[a-z0-9.-]+\.vercel\.app|http://(localhost|127\.0\.0\.1):\d+"
    jwt_secret: str = "medidash-demo-secret-change-me"
    jwt_expire_hours: int = 168
    demo_password: str = "demo1234"
    order_seq_start: int = 1041
    eta_minutes: int = 18
    partner_name: str = "Arjun"
    partner_rating: float = 4.9
    partner_phone: str = "+91 90000 10420"
    pharmacy_name: str = "MediDash Partner Pharmacy"

    @field_validator("database_url")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if value.startswith("postgres://"):
            value = "postgresql+psycopg://" + value.removeprefix("postgres://")
        elif value.startswith("postgresql://") and "+psycopg" not in value:
            value = "postgresql+psycopg://" + value.removeprefix("postgresql://")
        # Neon serverless: use the pooled (pgbouncer) host from Vercel.
        if "neon.tech" in value and "-pooler" not in value:
            value = re.sub(r"@(ep-[^.]+)\.", r"@\1-pooler.", value, count=1, flags=re.I)
        if "neon.tech" in value and "sslmode=" not in value:
            value += ("&" if "?" in value else "?") + "sslmode=require"
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
