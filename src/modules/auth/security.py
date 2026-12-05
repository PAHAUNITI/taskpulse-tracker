"""
Утилиты криптографической безопасности и валидации модуля аутентификации.
"""

import hashlib
import os
import secrets
from typing import Tuple

from src.domain.exceptions import ValidationError
from src.domain.validators import validate_email_address

MIN_PASSWORD_LEN = 6
MAX_PASSWORD_LEN = 128
SALT_LENGTH_BYTES = 16
DEFAULT_PBKDF2_ROUNDS = 100_000


def hash_password(
    password: str, iterations: int = DEFAULT_PBKDF2_ROUNDS
) -> Tuple[str, str]:
    """
    Формирует криптостойкий хэш пароля по PBKDF2-HMAC-SHA256 и случайной соли.

    Args:
        password: Сырой пароль пользователя.
        iterations: Число итераций хэширования.

    Returns:
        Кортеж (хэш_пароля_hex, соль_hex).
    """
    if not isinstance(password, str) or not password.strip():
        raise ValueError("Пароль не может быть пустым или состоять только из пробелов.")

    if len(password) < MIN_PASSWORD_LEN or len(password) > MAX_PASSWORD_LEN:
        raise ValueError(
            f"Пароль должен содержать от {MIN_PASSWORD_LEN} до {MAX_PASSWORD_LEN} символов."
        )

    salt = os.urandom(SALT_LENGTH_BYTES)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return key.hex(), salt.hex()


def verify_password(
    password: str,
    password_hash_hex: str,
    salt_hex: str,
    iterations: int = DEFAULT_PBKDF2_ROUNDS,
) -> bool:
    """
    Проверяет пароль на соответствие сохраненному хэшу с защитой от timing-атак.
    """
    try:
        salt = bytes.fromhex(salt_hex)
        key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
        return secrets.compare_digest(key.hex(), password_hash_hex)
    except Exception:
        return False


def validate_email_format(email: str) -> bool:
    """Проверяет формат адреса электронной почты через единый доменный валидатор."""
    try:
        validate_email_address(email)
        return True
    except ValidationError:
        return False
