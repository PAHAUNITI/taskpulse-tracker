"""
Аналитические утилиты для расчета трудозатрат и метрик прогресса.
"""

from typing import Any, Dict, List

from src.domain.contracts import Task, TaskStatus, Worklog
from src.domain.validators import validate_number_range


def calculate_task_progress(spent_minutes: int, estimated_minutes: int) -> float:
    """Рассчитывает процент выработки задачи от 0.0 до 100.0."""
    if estimated_minutes <= 0:
        return 0.0
    progress = (spent_minutes / estimated_minutes) * 100.0
    return round(min(100.0, max(0.0, progress)), 1)


def calculate_user_total_hours(worklogs: List[Worklog], user_id: str) -> float:
    """Суммирует все списанные часы указанного пользователя."""
    total_minutes = sum(w.duration_minutes for w in worklogs if w.user_id == user_id)
    return round(total_minutes / 60.0, 2)


def calculate_sprint_burndown(tasks: List[Task], capacity_hours: float) -> Dict[str, Any]:
    """Рассчитывает сводные аналитические метрики спринта и данные Burndown."""
    safe_capacity = round(
        float(
            validate_number_range(
                capacity_hours, "Емкость команды", min_value=0.0, max_value=10000.0
            )
        ),
        2,
    )
    total_estimated_min = sum(t.estimated_minutes for t in tasks)
    total_spent_min = sum(t.spent_minutes for t in tasks)
    total_remaining_min = sum(t.remaining_minutes for t in tasks)
    completed_est_min = sum(t.estimated_minutes for t in tasks if t.status == TaskStatus.DONE)

    completion_rate = 0.0
    effort_rate = 0.0
    if total_estimated_min > 0:
        completion_rate = round((completed_est_min / total_estimated_min) * 100.0, 1)
        effort_rate = round(min(100.0, (total_spent_min / total_estimated_min) * 100.0), 1)

    return {
        "planned_hours": round(total_estimated_min / 60.0, 2),
        "spent_hours": round(total_spent_min / 60.0, 2),
        "remaining_hours": round(total_remaining_min / 60.0, 2),
        "capacity_hours": safe_capacity,
        "completed_tasks": sum(1 for t in tasks if t.status == TaskStatus.DONE),
        "total_tasks": len(tasks),
        "completion_rate": completion_rate,
        "effort_rate": effort_rate,
    }
