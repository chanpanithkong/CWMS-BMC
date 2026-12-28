from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "Car Wash & Detailing Management System"
    APP_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"
    TZ: str = "Asia/Phnom_Penh"

    # Default to local SQLite async for instant zero-config local dev; overridden by DATABASE_URL in Docker/Prod
    DATABASE_URL: str = "sqlite+aiosqlite:///./cwds_dev.db"

    JWT_SECRET_KEY: str = "cwds_dev_only_secret_change_in_production_min_32_chars"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Testing only: sign-in with the published passwords of SEED_USERS, and their list on the sign-in page
    ALLOW_DEMO_LOGINS: bool = False

    # SEC-07 / FR-004: without a second factor nobody changes branches, grants or role permissions
    PRIVILEGED_MFA_REQUIRED: bool = True

    # Payment provider events are signed with this secret (SEC-14). Empty = every event is recorded as unverified.
    PROVIDER_EVENT_SECRET: str = ""

    # Customer messages (reminders, ready notices) go to this address of the approved SMS or chat adapter.
    # Empty = they stay in the outbox with a reason, and staff can phone the customer.
    CUSTOMER_MESSAGE_URL: str = ""
    CUSTOMER_MESSAGE_SECRET: str = ""

    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost",
    ]

    DEFAULT_EXCHANGE_RATE_KHR: float = 4000.0
    DEFAULT_VAT_RATE_PCT: float = 10.0
    KHR_ROUNDING_STEP: int = 100

    UPLOAD_DIR: str = "./uploads"
    MINIO_ENDPOINT: str = ""
    MINIO_PUBLIC_ENDPOINT: str = ""
    MINIO_ACCESS_KEY: str = ""
    MINIO_SECRET_KEY: str = ""

    # Written by ops/backup.sh; empty or missing folder = no backup checks (local development)
    BACKUP_DIR: str = ""

    ENABLE_BACKGROUND_WORKER: bool = True
    HOUSEKEEPING_INTERVAL_SECONDS: int = 300

    # Staff alerts by Telegram, webhook, SMS and email
    MESSAGING_ENABLED: bool = True
    MESSAGING_SECRET_KEY: str = ""
    MESSAGING_INTERVAL_SECONDS: int = 15


@lru_cache
def get_settings() -> Settings:
    return Settings()
