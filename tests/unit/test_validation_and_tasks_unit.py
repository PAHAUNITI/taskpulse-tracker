"""
Модульные тесты (Unit Tests) валидаторов и движка задач Kanban (День 10).
Проверяемые единицы: validate_optional_text, validate_number_range, TaskService.
"""

import pytest

from src.domain.contracts import TaskPriority, TaskStatus, TaskType, UserRole
from src.domain.exceptions import (
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)
from src.domain.validators import validate_number_range, validate_optional_text
from src.modules.tasks.service import TaskService


class TestDomainValidatorsUnit:
    """Модульные тесты оставшихся веток domain/validators.py."""

    def test_validate_optional_text_branches_and_max_boundary(self):
        """UT-09: Проверка None, точной верхней границы, превышения max_len и нестрокового типа."""
        assert validate_optional_text(None, "Описание", max_len=10) == ""
        assert validate_optional_text("  текст  ", "Описание", max_len=10) == "текст"
        assert validate_optional_text("1234567890", "Описание", max_len=10) == "1234567890"

        with pytest.raises(ValidationError, match="быть строкой"):
            validate_optional_text(123, "Описание", max_len=10)
        with pytest.raises(ValidationError, match="не должно превышать 10"):
            validate_optional_text("12345678901", "Описание", max_len=10)

    def test_validate_number_range_integer_only_and_boundaries(self):
        """UT-10: Проверка integer_only=True против float и точных числовых границ."""
        assert validate_number_range(0, "WIP", min_value=0, max_value=100, integer_only=True) == 0
        assert (
            validate_number_range(100, "WIP", min_value=0, max_value=100, integer_only=True) == 100
        )

        with pytest.raises(ValidationError, match="целым числом"):
            validate_number_range(3.5, "WIP", min_value=0, max_value=100, integer_only=True)
        with pytest.raises(ValidationError, match="от 0 до 100"):
            validate_number_range(-1, "WIP", min_value=0, max_value=100, integer_only=True)


class TestTaskServiceUnit:
    """Модульные тесты сервисных методов TaskService (tasks/service.py)."""

    def test_set_wip_limit_rbac_and_validation(self):
        """UT-11: Смена WIP-лимита Тимлидом/Админом и отказ Разработчику/некорректному статусу."""
        svc = TaskService()
        svc.set_wip_limit(TaskStatus.IN_PROGRESS, 5, UserRole.TEAM_LEAD)
        assert svc._wip_limits[TaskStatus.IN_PROGRESS] == 5

        with pytest.raises(PermissionDeniedError, match="Тимлиду"):
            svc.set_wip_limit(TaskStatus.IN_PROGRESS, 2, UserRole.DEVELOPER)
        with pytest.raises(ValidationError, match="статус"):
            svc.set_wip_limit("INVALID", 2, UserRole.ADMINISTRATOR)  # type: ignore[arg-type]

    def test_create_task_rejects_invalid_priority_or_type(self):
        """UT-12: Отклонение некорректного перечисления TaskPriority или TaskType."""
        svc = TaskService()
        with pytest.raises(ValidationError, match="тип или приоритет"):
            svc.create_task(
                project_id="prj_1",
                title="Валидный заголовок",
                description="",
                priority="URGENT",  # type: ignore[arg-type]
                task_type=TaskType.BUG,
                estimated_hours=1.0,
                creator_id="u_1",
                actor_role=UserRole.DEVELOPER,
            )

    def test_get_task_and_save_task_not_found(self):
        """UT-13: Исключение NotFoundError при запросе или сохранении несуществующей задачи."""
        svc = TaskService()
        task = svc.create_task(
            "prj_1",
            "Реальная задача",
            "",
            TaskPriority.MEDIUM,
            TaskType.TASK,
            2.0,
            "u_1",
            UserRole.DEVELOPER,
        )
        assert svc.get_task(task.id).issue_key == "TP-101"

        with pytest.raises(NotFoundError, match="не найдена"):
            svc.get_task("task_999")

        ghost_task = type(task)(
            id="task_999",
            issue_key="TP-999",
            project_id="prj_1",
            title="Призрак",
            description="",
            task_type=TaskType.TASK,
            priority=TaskPriority.LOW,
            status=TaskStatus.BACKLOG,
            creator_id="u_1",
        )
        with pytest.raises(NotFoundError, match="несуществующую"):
            svc.save_task(ghost_task)

    def test_observer_blocked_and_same_status_idempotent(self):
        """UT-14: Блокировка OBSERVER в TaskService и идемпотентность перевода в тот же статус."""
        svc = TaskService()
        task = svc.create_task(
            "prj_1",
            "Тест статуса",
            "",
            TaskPriority.LOW,
            TaskType.FEATURE,
            1.0,
            "u_1",
            UserRole.DEVELOPER,
        )

        same = svc.move_task_status(task.id, TaskStatus.BACKLOG, UserRole.DEVELOPER)
        assert same is task

        with pytest.raises(PermissionDeniedError, match="Наблюдатель"):
            svc.move_task_status(task.id, TaskStatus.TODO, UserRole.OBSERVER)
        with pytest.raises(PermissionDeniedError, match="Наблюдатель"):
            svc.assign_task(task.id, "u_1", UserRole.OBSERVER)

    def test_filter_tasks_by_priority_and_assignee(self):
        """UT-15: Фильтрация задач по приоритету CRITICAL и идентификатору исполнителя."""
        svc = TaskService()
        t1 = svc.create_task(
            "prj_1",
            "Баг логина",
            "",
            TaskPriority.CRITICAL,
            TaskType.BUG,
            2.0,
            "u_1",
            UserRole.DEVELOPER,
        )
        t2 = svc.create_task(
            "prj_1",
            "UI кнопка",
            "",
            TaskPriority.LOW,
            TaskType.TASK,
            1.0,
            "u_1",
            UserRole.DEVELOPER,
        )
        svc.assign_task(t1.id, "dev_1", UserRole.TEAM_LEAD)
        svc.assign_task(t2.id, "dev_2", UserRole.TEAM_LEAD)

        assert [t.issue_key for t in svc.filter_tasks(priority=TaskPriority.CRITICAL)] == ["TP-101"]
        assert [t.issue_key for t in svc.filter_tasks(assignee_id="dev_2")] == ["TP-102"]

    def test_filter_tasks_combined_criteria_and_empty_match(self):
        """Проверка комбинированной фильтрации по статусу, приоритету, исполнителю и query."""
        svc = TaskService()
        t1 = svc.create_task(
            "prj_1",
            "Оптимизация доски",
            "Ускорить рендеринг Kanban",
            TaskPriority.HIGH,
            TaskType.REFACTOR,
            3.0,
            "u_1",
            UserRole.TEAM_LEAD,
        )
        svc.assign_task(t1.id, "dev_1", UserRole.TEAM_LEAD)
        svc.move_task_status(t1.id, TaskStatus.TODO, UserRole.DEVELOPER)

        matched = svc.filter_tasks(
            status=TaskStatus.TODO,
            priority=TaskPriority.HIGH,
            assignee_id="dev_1",
            query="kanban",
        )
        assert [t.issue_key for t in matched] == ["TP-101"]
        assert svc.filter_tasks(status=TaskStatus.DONE, query="kanban") == []
