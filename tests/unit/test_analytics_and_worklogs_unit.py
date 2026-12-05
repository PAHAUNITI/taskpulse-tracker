"""
Модульные тесты (Unit Tests) аналитики спринта и сервиса учёта времени (День 10).
Проверяемые единицы: calculate_task_progress, calculate_user_total_hours,
calculate_sprint_burndown, TimeTrackingService.
"""

import pytest

from src.domain.contracts import TaskPriority, TaskType, UserRole, Worklog
from src.domain.exceptions import PermissionDeniedError, ValidationError
from src.modules.tasks.service import TaskService
from src.modules.time_tracking.analytics import (
    calculate_sprint_burndown,
    calculate_task_progress,
    calculate_user_total_hours,
)
from src.modules.time_tracking.service import TimeTrackingService


class TestTimeTrackingAnalyticsUnit:
    """Модульные тесты аналитических функций (time_tracking/analytics.py)."""

    @pytest.mark.parametrize(
        "spent,estimated,expected",
        [
            (0, 120, 0.0),
            (60, 120, 50.0),
            (180, 120, 100.0),
            (30, 0, 0.0),
            (30, -10, 0.0),
        ],
    )
    def test_calculate_task_progress_variants_and_boundaries(self, spent, estimated, expected):
        """UT-16: Расчёт прогресса задачи при 0%, 50%, перерасходе (>100%) и оценке <= 0."""
        assert calculate_task_progress(spent, estimated) == expected

    def test_calculate_user_total_hours_aggregation(self):
        """UT-17: Суммирование трудозатрат сотрудника из списка Worklog."""
        logs = [
            Worklog("w1", "t1", "dev_a", 90, "API", "2026-12-03T10:00:00Z"),
            Worklog("w2", "t2", "dev_a", 45, "Tests", "2026-12-03T11:00:00Z"),
            Worklog("w3", "t1", "dev_b", 60, "Review", "2026-12-03T12:00:00Z"),
        ]
        assert calculate_user_total_hours(logs, "dev_a") == 2.25
        assert calculate_user_total_hours(logs, "dev_b") == 1.0
        assert calculate_user_total_hours(logs, "dev_none") == 0.0

    def test_calculate_sprint_burndown_empty_and_capacity_bounds(self):
        """UT-18: Нулевой скоуп задач и граничные значения ёмкости команды [0.0; 10000.0]."""
        empty_metrics = calculate_sprint_burndown([], capacity_hours=0.0)
        assert empty_metrics["planned_hours"] == 0.0
        assert empty_metrics["completion_rate"] == 0.0
        assert empty_metrics["effort_rate"] == 0.0

        max_metrics = calculate_sprint_burndown([], capacity_hours=10000.0)
        assert max_metrics["capacity_hours"] == 10000.0

        with pytest.raises(ValidationError):
            calculate_sprint_burndown([], capacity_hours=-0.1)
        with pytest.raises(ValidationError):
            calculate_sprint_burndown([], capacity_hours=10000.1)


class TestTimeTrackingServiceUnit:
    """Модульные тесты сервиса TimeTrackingService (time_tracking/service.py)."""

    def test_log_work_observer_denied(self):
        """UT-19: Запрет списания рабочего времени для роли OBSERVER (PermissionDeniedError)."""
        task_svc = TaskService()
        time_svc = TimeTrackingService(task_svc)
        t = task_svc.create_task(
            "prj_1",
            "Списание времени",
            "",
            TaskPriority.MEDIUM,
            TaskType.TASK,
            2.0,
            "u_1",
            UserRole.DEVELOPER,
        )

        with pytest.raises(PermissionDeniedError, match="Наблюдатель"):
            time_svc.log_work(t.id, 30, "u_obs", "Попытка", UserRole.OBSERVER)

    def test_get_worklogs_by_task_and_by_user(self):
        """UT-20: Выборка записей Worklog по задаче и сотруднику на границах 1 и 1440 минут."""
        task_svc = TaskService()
        time_svc = TimeTrackingService(task_svc)
        t1 = task_svc.create_task(
            "prj_1",
            "Задача A",
            "",
            TaskPriority.HIGH,
            TaskType.FEATURE,
            3.0,
            "u_1",
            UserRole.DEVELOPER,
        )
        t2 = task_svc.create_task(
            "prj_1", "Задача B", "", TaskPriority.LOW, TaskType.BUG, 1.0, "u_1", UserRole.DEVELOPER
        )

        wl_min = time_svc.log_work(t1.id, 1, "dev_1", "Минимум 1 мин", UserRole.DEVELOPER)
        wl_max = time_svc.log_work(t2.id, 1440, "dev_2", "Максимум сутки", UserRole.DEVELOPER)

        assert [w.id for w in time_svc.get_worklogs_by_task(t1.id)] == [wl_min.id]
        assert [w.id for w in time_svc.get_worklogs_by_user("dev_2")] == [wl_max.id]
        assert time_svc.get_worklogs_by_task("missing") == []
