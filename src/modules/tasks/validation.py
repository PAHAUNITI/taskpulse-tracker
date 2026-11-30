"""
Валидаторы входных данных для сущности Task.
"""

from typing import Any
from src.domain.exceptions import ValidationError
from src.domain.validators import (
    require_non_empty_string,
    validate_number_range,
    validate_optional_text,
)


def validate_task_input(title: Any, estimated_hours: Any, description: Any = "") -> tuple[str, float, str]:
    """
    Проверяет корректность названия, оценки трудоемкости и описания задачи.

    Returns:
        Кортеж очищенных значений (clean_title, valid_hours, clean_description).
    """
    clean_title = require_non_empty_string(title, "Название задачи", min_len=3, max_len=200)
    valid_hours = validate_number_range(
        estimated_hours,
        "Оценка трудоемкости",
        min_value=0.02,
        max_value=1000.0,
        strictly_positive=True,
    )
    if round(valid_hours * 60) < 1:
        raise ValidationError("Минимальная оценка трудоемкости составляет 1 минуту.")
    clean_description = validate_optional_text(description, "Описание задачи", max_len=2000)
    return clean_title, float(valid_hours), clean_description
