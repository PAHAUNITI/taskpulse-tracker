"""
Единый модуль логирования событий приложения «TaskPulse».
Поддерживает запись в файл application.log, стандартные уровни (DEBUG..CRITICAL),
автоматическую фильтрацию секретов и безопасное освобождение файловых ресурсов.
"""

import logging
from pathlib import Path
import re
from typing import Optional

from src.domain.exceptions import StorageError


DEFAULT_LOG_FILE = "application.log"
LOG_FORMAT = "%(asctime)s %(levelname)s [%(name)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_KV_SECRET_PATTERN = re.compile(
    r"(?i)\b(password|passwd|pwd|token|secret|jwt|salt|password_hash|api_key)\b"
    r"\s*([=:])\s*(['\"]?)([^'\",\s;\]\)]+)\3"
)
_HEX_TOKEN_PATTERN = re.compile(r"\b[0-9a-fA-F]{32,}\b")


def sanitize_log_text(message: str) -> str:
    """Удаляет пароли, токены и длинные секретные ключи из текста лог-записи."""
    masked = _KV_SECRET_PATTERN.sub(r"\1\2\3***REDACTED***\3", message)
    return _HEX_TOKEN_PATTERN.sub("***REDACTED***", masked)


class SensitiveDataFilter(logging.Filter):
    """Фильтр логирования, предотвращающий утечку паролей и токенов в журналы."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Маскирует чувствительные данные в сообщении и аргументах записи."""
        formatted = record.getMessage()
        record.msg = sanitize_log_text(formatted)
        record.args = None
        return True


def close_logging() -> None:
    """Безопасно сбрасывает буферы и закрывает все файловые обработчики логгера."""
    root_logger = logging.getLogger("taskpulse")
    for handler in list(root_logger.handlers):
        try:
            handler.flush()
        except OSError:
            pass
        finally:
            handler.close()
            root_logger.removeHandler(handler)


def configure_logging(
    log_file: str | Path = DEFAULT_LOG_FILE,
    level: int = logging.INFO,
    enable_console: bool = False,
) -> logging.Logger:
    """
    Инициализирует корневой логгер TaskPulse с записью в файл application.log.

    Raises:
        StorageError: При невозможности создать каталог или открыть файл журнала.
    """
    root_logger = logging.getLogger("taskpulse")
    root_logger.setLevel(level)
    root_logger.propagate = False
    close_logging()

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)
    security_filter = SensitiveDataFilter()

    file_path = Path(log_file)
    try:
        if file_path.parent and str(file_path.parent) != ".":
            file_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(file_path, mode="a", encoding="utf-8")
    except OSError as err:
        raise StorageError(
            f"Cannot open log file '{file_path}': {err}",
            user_message="Ошибка доступа к файлу журнала событий.",
            details={"log_file": str(file_path)},
        ) from err

    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    file_handler.addFilter(security_filter)
    root_logger.addHandler(file_handler)

    if enable_console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        console_handler.addFilter(security_filter)
        root_logger.addHandler(console_handler)

    return root_logger


def get_logger(module_name: Optional[str] = None) -> logging.Logger:
    """Возвращает дочерний логгер для конкретного модуля подсистемы TaskPulse."""
    if not module_name:
        return logging.getLogger("taskpulse")
    clean = module_name.removeprefix("src.").removeprefix("taskpulse.")
    return logging.getLogger(f"taskpulse.{clean}")
