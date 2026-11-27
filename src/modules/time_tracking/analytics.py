"""
Аналитические утилиты для расчета трудозатрат и метрик прогресса.
"""

from typing import Any, Dict, List
from src.domain.contracts import Task, TaskStatus, Worklog


def calculate_task_progress(spent_minutes: int, estimated_minutes: int) -> float:
    """
    Рассчитывает процент выработки задачи.
    
    Returns:
        Процент выполнения от 0.0 до 100.0 (с округлением до 1 знака).
    """
    if estimated_minutes <= 0:
        return 0.0
    progress = (spent_minutes / estimated_minutes) * 100.0
    return round(min(100.0, max(0.0, progress)), 1)


def calculate_user_total_hours(worklogs: List[Worklog], user_id: str) -> float:
    """Суммирует все списанные часы указанного пользователя."""
    total_minutes = sum(w.duration_minutes for w in worklogs if w.user_id == user_id)
    return round(total_minutes / 60.0, 2)


def calculate_sprint_burndown(tasks: List[Task], capacity_hours: float) -> Dict[str, Any]:
    """
    Рассчитывает сводные аналитические метрики спринта и данные Burndown.
    
    Args:
        tasks: Список задач спринта
        capacity_hours: Доступная суммарная емкость команды в часах
        
    Returns:
        Словарь со сводными метриками спринта.
    """
    total_estimated_min = sum(t.estimated_minutes for t in tasks)
    total_spent_min = sum(t.spent_minutes for t in tasks)
    total_remaining_min = sum(t.remaining_minutes for t in tasks)

    planned_hours = round(total_estimated_min / 60.0, 2)
    spent_hours = round(total_spent_min / 60.0, 2)
    remaining_hours = round(total_remaining_min / 60.0, 2)

    completed_count = sum(1 for t in tasks if t.status == TaskStatus.DONE)
    total_count = len(tasks)

    completion_rate = 0.0
    if planned_hours > 0:
        completion_rate = round(min(100.0, (spent_hours / planned_hours) * 100.0), 1)

    return {
        "planned_hours": planned_hours,
        "spent_hours": spent_hours,
        "remaining_hours": remaining_hours,
        "capacity_hours": round(capacity_hours, 2),
        "completed_tasks": completed_count,
        "total_tasks": total_count,
        "completion_rate": completion_rate,
    }
