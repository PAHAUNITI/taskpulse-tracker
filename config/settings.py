"""
Application Configuration Settings for TaskPulse.
Stores environment-driven configurations and defaults.
"""

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ENVIRONMENT = "development"
DEFAULT_DATABASE_URL = "sqlite:///taskpulse.db"
DEFAULT_JWT_SECRET = "insecure-default-change-in-production"
DEFAULT_JWT_EXPIRY_MINUTES = 1440  # 24 часа
DEFAULT_WIP_LIMIT = 3
DEFAULT_PASSWORD_SALT_ROUNDS = 100000
DEFAULT_UPLOAD_DIR = "data/uploads"
DEFAULT_MAX_UPLOAD_MB = 10


def _load_dotenv_file() -> None:
    """Подгружает локальный .env из корня проекта без перезаписи уже заданных env."""
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.is_file():
        return
    try:
        lines = env_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        clean_key = key.strip()
        clean_val = val.strip().strip("\"'")
        if clean_key and clean_key not in os.environ:
            os.environ[clean_key] = clean_val


def _parse_bool_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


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
    upload_dir: str = DEFAULT_UPLOAD_DIR
    max_upload_mb: int = DEFAULT_MAX_UPLOAD_MB
    seed_demo: bool = True
    allow_demo_switch: bool = True
    public_register: bool = True
    allowed_origins: str = ""


def load_config() -> AppConfig:
    """Загружает конфигурацию из env-переменных (и .env) со значениями по умолчанию."""
    _load_dotenv_file()
    env = os.getenv("APP_ENV") or os.getenv("NODE_ENV", DEFAULT_ENVIRONMENT)
    is_prod = env.strip().lower() == "production"
    return AppConfig(
        app_name=os.getenv("APP_NAME", "TaskPulse"),
        app_version=os.getenv("APP_VERSION", "1.0.0"),
        environment=env,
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
        upload_dir=os.getenv("UPLOAD_DIR", DEFAULT_UPLOAD_DIR),
        max_upload_mb=int(os.getenv("MAX_UPLOAD_MB", str(DEFAULT_MAX_UPLOAD_MB))),
        seed_demo=_parse_bool_env("TASKPULSE_SEED_DEMO", default=not is_prod),
        allow_demo_switch=_parse_bool_env("TASKPULSE_ALLOW_DEMO_SWITCH", default=not is_prod),
        public_register=_parse_bool_env("TASKPULSE_PUBLIC_REGISTER", default=True),
        allowed_origins=os.getenv("ALLOWED_ORIGINS", ""),
    )
