"""
Валидаторы входных данных для сущности Task.
"""

from typing import Any

from src.domain.validators import (
    require_non_empty_string,
    validate_number_range,
    validate_optional_text,
)

MIN_TASK_TITLE_LEN = 3
MAX_TASK_TITLE_LEN = 200
MIN_ESTIMATED_HOURS = 0.02
MAX_ESTIMATED_HOURS = 1000.0
MAX_TASK_DESC_LEN = 2000


def validate_task_input(
    title: Any, estimated_hours: Any, description: Any = ""
) -> tuple[str, float, str]:
    """
    Проверяет корректность названия, оценки трудоемкости и описания задачи.

    Returns:
        Кортеж очищенных значений (clean_title, valid_hours, clean_description).
    """
    clean_title = require_non_empty_string(
        title, "Название задачи", min_len=MIN_TASK_TITLE_LEN, max_len=MAX_TASK_TITLE_LEN
    )
    valid_hours = validate_number_range(
        estimated_hours,
        "Оценка трудоемкости",
        min_value=MIN_ESTIMATED_HOURS,
        max_value=MAX_ESTIMATED_HOURS,
        strictly_positive=True,
    )
    clean_description = validate_optional_text(
        description, "Описание задачи", max_len=MAX_TASK_DESC_LEN
    )
    return clean_title, float(valid_hours), clean_description
