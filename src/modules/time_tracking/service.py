"""
Сервис учета трудозатрат и регистрации рабочего времени (Time Tracking & Worklog Service).
"""

from typing import Dict, List
import uuid
from src.domain.contracts import UserRole, Worklog, log_work_time
from src.domain.exceptions import PermissionDeniedError, ValidationError
from src.infrastructure.logger import get_logger
from src.modules.tasks.service import TaskService


logger = get_logger("time_tracking")


class TimeTrackingService:
    """Сервис регистрации списания времени по задачам."""

    def __init__(self, task_service: TaskService):
        self._task_service = task_service
        self._worklogs: Dict[str, Worklog] = {}

    @staticmethod
    def _validate_worklog_input(
        task_id: str,
        duration_minutes: int,
        user_id: str,
        actor_role: UserRole,
    ) -> None:
        """Проверяет права доступа и корректность длительности списания времени."""
        if actor_role == UserRole.OBSERVER:
            logger.warning("Worklog denied for OBSERVER user_id=%s", user_id)
            raise PermissionDeniedError("Наблюдатель не имеет прав на списание рабочего времени.")

        if isinstance(duration_minutes, bool) or not isinstance(duration_minutes, int):
            logger.warning("Invalid duration type for worklog on task=%s", task_id)
            raise ValidationError("Длительность списания должна быть целым числом минут.")

        if duration_minutes <= 0:
            logger.warning("Non-positive duration (%s) rejected on task=%s", duration_minutes, task_id)
            raise ValidationError("Длительность списания должна быть строго больше 0 минут.")

        if duration_minutes > 1440:
            logger.warning("Excessive duration (%s min) rejected on task=%s", duration_minutes, task_id)
            raise ValidationError("Нельзя списать более 24 часов за одну запись.")

    def log_work(
        self,
        task_id: str,
        duration_minutes: int,
        user_id: str,
        comment: str,
        actor_role: UserRole,
    ) -> Worklog:
        """Регистрирует затраченное рабочее время и обновляет счетчики задачи."""
        self._validate_worklog_input(task_id, duration_minutes, user_id, actor_role)
        task = self._task_service.find_task(task_id)
        worklog_id = f"wl_{uuid.uuid4().hex[:8]}"
        safe_comment = comment.strip() if isinstance(comment, str) and comment.strip() else "Без комментария"

        updated_task, worklog = log_work_time(
            task=task,
            duration_minutes=duration_minutes,
            user_id=user_id,
            comment=safe_comment,
            worklog_id=worklog_id,
        )
        self._task_service.save_task(updated_task)
        self._worklogs[worklog_id] = worklog
        logger.info(
            "Worklog recorded: id=%s task=%s minutes=%s user_id=%s",
            worklog_id,
            updated_task.issue_key,
            duration_minutes,
            user_id,
        )
        return worklog

    def get_worklogs_by_task(self, task_id: str) -> List[Worklog]:
        """Возвращает все списания времени по конкретной задаче."""
        return [w for w in self._worklogs.values() if w.task_id == task_id]

    def get_worklogs_by_user(self, user_id: str) -> List[Worklog]:
        """Возвращает все списания времени конкретного сотрудника."""
        return [w for w in self._worklogs.values() if w.user_id == user_id]
