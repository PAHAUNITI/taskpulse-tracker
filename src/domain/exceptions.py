"""
Иерархия доменных и инфраструктурных исключений программной системы «TaskPulse».
Обеспечивает разделение технического описания (для журнала) и безопасного ответа пользователю.
"""

from typing import Any, Dict, Optional


class DomainError(Exception):
    """Базовый класс для всех контролируемых исключений системы TaskPulse."""

    default_code: str = "DOMAIN_ERROR"
    default_user_message: str = "Ошибка выполнения операции."

    def __init__(
        self,
        message: str,
        *,
        error_code: Optional[str] = None,
        user_message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code or self.default_code
        self.user_message = user_message or message or self.default_user_message
        self.details: Dict[str, Any] = dict(details) if details else {}


class ValidationError(DomainError):
    """Ошибка валидации входных данных (пустые поля, неверный тип, формат или диапазон)."""

    default_code = "VALIDATION_ERROR"
    default_user_message = "Переданы некорректные входные данные."


class NotFoundError(DomainError):
    """Исключение при обращении к отсутствующей сущности (задаче, пользователю, записи)."""

    default_code = "NOT_FOUND"
    default_user_message = "Запрашиваемый объект не найден."


class AuthenticationError(DomainError):
    """Ошибка аутентификации пользователя или недействительности сессии."""

    default_code = "AUTHENTICATION_ERROR"
    default_user_message = "Ошибка входа в систему. Проверьте логин и пароль."


class PermissionDeniedError(DomainError):
    """Нарушение прав ролевой модели доступа (RBAC)."""

    default_code = "PERMISSION_DENIED"
    default_user_message = "Недостаточно прав для выполнения данной операции."


class BusinessRuleError(DomainError):
    """Базовый класс исключений при нарушении бизнес-ограничений предметной области."""

    default_code = "BUSINESS_RULE_VIOLATION"
    default_user_message = "Операция нарушает бизнес-правила системы."


class WipLimitExceededError(BusinessRuleError):
    """Превышение допустимого числа параллельных задач в колонке (WIP-лимит)."""

    default_code = "WIP_LIMIT_EXCEEDED"
    default_user_message = "Превышен лимит незавершенных задач (WIP) для выбранной колонки."


class InvalidStatusTransitionError(BusinessRuleError):
    """Попытка недопустимого перехода статуса в жизненном цикле задачи."""

    default_code = "INVALID_STATUS_TRANSITION"
    default_user_message = "Недопустимый переход статуса задачи."


class ConflictError(BusinessRuleError):
    """Конфликт состояния или уникальности (дубликат учетной записи, закрытый тикет)."""

    default_code = "STATE_CONFLICT"
    default_user_message = "Конфликт данных или текущего состояния объекта."


class StorageError(DomainError):
    """Ошибка доступа к файлу, журналу логирования или внешнему хранилищу данных."""

    default_code = "STORAGE_ERROR"
    default_user_message = (
        "Временная ошибка доступа к хранилищу данных. Обратитесь к администратору."
    )
