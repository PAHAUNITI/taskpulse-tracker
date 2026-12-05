"""
Application Configuration Settings for TaskPulse.
Stores environment-driven configurations and defaults.
"""

import os
from dataclasses import dataclass

DEFAULT_ENVIRONMENT = "development"
DEFAULT_DATABASE_URL = "sqlite:///taskpulse.db"
DEFAULT_JWT_SECRET = "insecure-default-change-in-production"
DEFAULT_JWT_EXPIRY_MINUTES = 1440  # 24 часа
DEFAULT_WIP_LIMIT = 3
DEFAULT_PASSWORD_SALT_ROUNDS = 100000


@dataclass(frozen=True)
class AppConfig:
    """Конфигурация программного комплекса TaskPulse."""

    app_name: str = "TaskPulse"
    app_version: str = "1.0.0"
    environment: str = DEFAULT_ENVIRONMENT
    database_url: str = DEFAULT_DATABASE_URL
    jwt_secret: str = DEFAULT_JWT_SECRET
    jwt_expiry_minutes: int = DEFAULT_JWT_EXPIRY_MINUTES
    wip_limit_default: int = DEFAULT_WIP_LIMIT
    password_salt_rounds: int = DEFAULT_PASSWORD_SALT_ROUNDS
    log_file: str = "application.log"
    log_level: str = "DEBUG"


def load_config() -> AppConfig:
    """Загружает конфигурацию из env-переменных с едиными значениями по умолчанию."""
    return AppConfig(
        app_name=os.getenv("APP_NAME", "TaskPulse"),
        app_version=os.getenv("APP_VERSION", "1.0.0"),
        environment=os.getenv("APP_ENV") or os.getenv("NODE_ENV", DEFAULT_ENVIRONMENT),
        database_url=os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL),
        jwt_secret=os.getenv("JWT_SECRET", DEFAULT_JWT_SECRET),
        jwt_expiry_minutes=int(
            os.getenv("JWT_EXPIRY_MINUTES", str(DEFAULT_JWT_EXPIRY_MINUTES))
        ),
        wip_limit_default=int(os.getenv("WIP_LIMIT_DEFAULT", str(DEFAULT_WIP_LIMIT))),
        password_salt_rounds=int(
            os.getenv("PASSWORD_SALT_ROUNDS", str(DEFAULT_PASSWORD_SALT_ROUNDS))
        ),
        log_file=os.getenv("LOG_FILE", "application.log"),
        log_level=os.getenv("LOG_LEVEL", "DEBUG"),
    )
