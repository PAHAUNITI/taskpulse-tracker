"""
Валидаторы входных данных для сущности Task.
"""

import math
from src.domain.exceptions import ValidationError


def validate_task_input(title: str, estimated_hours: float) -> None:
    """Проверяет корректность названия и оценки трудоемкости задачи."""
    if not isinstance(title, str) or len(title.strip()) < 3:
        raise ValidationError("Название задачи должно содержать минимум 3 символа.")

    if len(title.strip()) > 200:
        raise ValidationError("Название задачи не должно превышать 200 символов.")

    if (
        isinstance(estimated_hours, bool)
        or not isinstance(estimated_hours, (int, float))
        or not math.isfinite(estimated_hours)
    ):
        raise ValidationError("Оценка трудоемкости должна быть конечным числом.")

    if estimated_hours <= 0:
        raise ValidationError("Оценка трудоемкости задачи должна быть строго больше нуля.")

    if round(estimated_hours * 60) < 1:
        raise ValidationError("Минимальная оценка трудоемкости составляет 1 минуту.")

    if estimated_hours > 1000:
        raise ValidationError("Слишком большая оценка трудоемкости (максимум 1000 часов).")
