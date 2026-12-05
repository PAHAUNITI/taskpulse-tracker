"""
Централизованные функции валидации входных данных и бизнес-ограничений «TaskPulse».
Обеспечивают проверку типов, обязательности, длины строк, числовых диапазонов и форматов.
"""

import math
import re
from typing import Any, Union

from .exceptions import PermissionDeniedError, ValidationError

EMAIL_REGEX = re.compile(
    r"^[a-zA-Z0-9][a-zA-Z0-9._%+-]*@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
)
MIN_EMAIL_LEN = 5
MAX_EMAIL_LEN = 120
MIN_PASSWORD_LEN = 6
MAX_PASSWORD_LEN = 128


def ensure_not_observer(
    actor_role: Any,
    denied_action: str,
    *,
    logger: Any = None,
    log_context: str = "",
) -> None:
    """Блокирует модифицирующие операции для роли OBSERVER (единый RBAC-guard)."""
    if getattr(actor_role, "value", actor_role) == "OBSERVER":
        if logger is not None:
            logger.warning(
                "Access denied for OBSERVER (%s): %s", denied_action, log_context
            )
        raise PermissionDeniedError(f"Наблюдатель не имеет прав на {denied_action}.")


def require_non_empty_string(
    value: Any,
    field_name: str,
    *,
    min_len: int = 1,
    max_len: int = 255,
) -> str:
    """
    Проверяет обязательность, строковый тип и допустимую длину строки.

    Raises:
        ValidationError: Если передана не строка, пустое значение или нарушены границы длины.
    """
    if not isinstance(value, str):
        raise ValidationError(
            f"Поле '{field_name}' должно быть строкой.",
            details={"field": field_name, "received_type": type(value).__name__},
        )
    cleaned = value.strip()
    if not cleaned:
        raise ValidationError(
            f"Поле '{field_name}' обязательно для заполнения и не может быть пустым."
        )
    if len(cleaned) < min_len or len(cleaned) > max_len:
        raise ValidationError(
            f"Длина поля '{field_name}' должна составлять от {min_len} до {max_len} символов."
        )
    return cleaned


def validate_optional_text(value: Any, field_name: str, *, max_len: int = 1000) -> str:
    """Проверяет необязательное текстовое поле на тип и максимальную длину."""
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValidationError(f"Поле '{field_name}' должно быть строкой.")
    cleaned = value.strip()
    if len(cleaned) > max_len:
        raise ValidationError(f"Поле '{field_name}' не должно превышать {max_len} символов.")
    return cleaned


def validate_number_range(
    value: Any,
    field_name: str,
    *,
    min_value: float,
    max_value: float,
    integer_only: bool = False,
    strictly_positive: bool = False,
) -> Union[int, float]:
    """
    Проверяет числовой тип (с защитой от bool, NaN, Inf) и вхождение в диапазон.

    Raises:
        ValidationError: При нарушении типа или границ допустимых значений.
    """
    if isinstance(value, bool):
        raise ValidationError(f"Поле '{field_name}' должно быть числом, а не логическим значением.")
    if integer_only and not isinstance(value, int):
        raise ValidationError(f"Поле '{field_name}' должно быть целым числом.")
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValidationError(f"Поле '{field_name}' должно быть конечным числом.")

    if strictly_positive and value <= 0:
        raise ValidationError(f"Поле '{field_name}' должно быть строго больше нуля.")
    if value < min_value or value > max_value:
        raise ValidationError(
            f"Значение поля '{field_name}' должно находиться в диапазоне "
            f"от {min_value} до {max_value}."
        )
    return value


def validate_email_address(email: Any) -> str:
    """Проверяет формат электронной почты и приводит ее к нижнему регистру."""
    cleaned = require_non_empty_string(
        email, "Email", min_len=MIN_EMAIL_LEN, max_len=MAX_EMAIL_LEN
    ).lower()
    if not EMAIL_REGEX.match(cleaned) or ".." in cleaned:
        raise ValidationError(f"Некорректный адрес электронной почты: {cleaned}")
    local_part, domain_part = cleaned.split("@", 1)
    if local_part.endswith((".", "-")) or any(
        not lbl or lbl.startswith("-") or lbl.endswith("-")
        for lbl in domain_part.split(".")
    ):
        raise ValidationError(f"Некорректный адрес электронной почты: {cleaned}")
    return cleaned


def validate_password_strength(
    password: Any, *, min_len: int = MIN_PASSWORD_LEN, max_len: int = MAX_PASSWORD_LEN
) -> str:
    """Проверяет тип, непустоту и длину пароля без обрезки внутренних символов."""
    if not isinstance(password, str) or not password.strip():
        raise ValidationError(
            "Пароль не может быть пустым или состоять только из пробелов."
        )
    if len(password) < min_len:
        raise ValidationError(
            f"Пароль должен содержать не менее {min_len} символов."
        )
    if len(password) > max_len:
        raise ValidationError(
            f"Пароль должен содержать не более {max_len} символов."
        )
    return password
