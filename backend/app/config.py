from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    app_name: str = "PlayEarn"
    sbp_sandbox_enabled: bool = False
    debug: bool = True
    database_url: str = "postgresql+psycopg2://playearn:playearn@localhost:5432/playearn"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "change-me-in-production-use-long-random-secret"
    jwt_secret: str = "change-me-jwt-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 30
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "noreply@playearn.example"
    # OfferwallAPI
    offerwall_api_key: str = ""
    offerwall_secret_key: str = ""
    offerwall_bearer_token: str = ""
    offerwall_base_url: str = "https://offerwallapi.com"
    # Platform economics (admin-configurable, defaults)
    platform_share_percent: float = 35.0  # platform keeps 35%, user gets 65%
    referral_percent: float = 10.0  # % of user reward to referrer
    min_withdrawal_rub: float = 100.0
    withdrawal_fee_percent: float = 2.0
    usdt_rub_rate: float = 0.0  # fallback, overridden by exchange_rates table / admin
    # Security
    rate_limit_per_minute: int = 60
    max_login_attempts: int = 5

    class Config:
        env_file = ".env"
        extra = "ignore"

@lru_cache
def get_settings() -> Settings:
    return Settings()
