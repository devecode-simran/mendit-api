from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "MediDash API"
    app_version: str = "1.0.0"
    environment: str = "demo"
    database_url: str = "sqlite:///medidash.db"
    cors_origin_regex: str = r"https://[a-z0-9.-]+\.vercel\.app|http://(localhost|127\.0\.0\.1):\d+"
    order_seq_start: int = 1041
    eta_minutes: int = 18
    partner_name: str = "Arjun"
    partner_rating: float = 4.9
    partner_phone: str = "+91 90000 10420"
    pharmacy_name: str = "MediDash Partner Pharmacy"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
