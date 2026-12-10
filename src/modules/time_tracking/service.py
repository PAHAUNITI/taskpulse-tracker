"""
Сервис учета трудозатрат и регистрации рабочего времени (Time Tracking & Worklog Service).
"""

import uuid
from typing import Any, Dict, List, Optional

from src.domain.contracts import TaskStatus, UserRole, Worklog, log_work_time
from src.domain.exceptions import ConflictError, ValidationError
from src.domain.validators import (
    ensure_not_observer,
    validate_number_range,
    validate_optional_text,
)
from src.infrastructure.logger import get_logger
from src.modules.tasks.service import TaskService

logger = get_logger("time_tracking")

MIN_WORKLOG_MINUTES = 1
MAX_WORKLOG_MINUTES = 1440
MAX_COMMENT_LEN = 500
DEFAULT_COMMENT = "Без комментария"


class TimeTrackingService:
    """Сервис регистрации списания времени по задачам."""

    def __init__(self, task_service: TaskService, storage: Optional[Any] = None) -> None:
        self._task_service = task_service
        self._storage = storage
        self._worklogs: Dict[str, Worklog] = {}
        if self._storage is not None:
            self.reload_from_storage()

    def reload_from_storage(self) -> None:
        """Загружает списания рабочего времени из SQLite."""
        self._worklogs.clear()
        if self._storage is None:
            return
        for wl in self._storage.load_worklogs():
            self._worklogs[wl.id] = wl

    def list_worklogs(self) -> List[Worklog]:
        """Возвращает все активные записи списания времени."""
        return list(self._worklogs.values())

    @staticmethod
    def _validate_worklog_input(
        task_id: str,
        duration_minutes: int,
        user_id: str,
        comment: str,
        actor_role: UserRole,
    ) -> str:
        """Проверяет права доступа, длительность и комментарий к списанию времени."""
        ensure_not_observer(
            actor_role,
            "списание рабочего времени",
            logger=logger,
            log_context=f"user_id={user_id}",
        )

        if (
            isinstance(duration_minutes, int)
            and not isinstance(duration_minutes, bool)
            and duration_minutes <= 0
        ):
            logger.warning(
                "Non-positive duration (%s) rejected on task=%s", duration_minutes, task_id
            )
            raise ValidationError("Длительность списания должна быть строго больше 0 минут.")

        validate_number_range(
            duration_minutes,
            "Длительность списания",
            min_value=MIN_WORKLOG_MINUTES,
            max_value=MAX_WORKLOG_MINUTES,
            integer_only=True,
            strictly_positive=True,
        )
        clean_comment = validate_optional_text(
            comment, "Комментарий к списанию", max_len=MAX_COMMENT_LEN
        )
        return clean_comment or DEFAULT_COMMENT

    def log_work(
        self,
        task_id: str,
        duration_minutes: int,
        user_id: str,
        comment: str,
        actor_role: UserRole,
    ) -> Worklog:
        """Регистрирует затраченное рабочее время и обновляет счетчики задачи."""
        safe_comment = self._validate_worklog_input(
            task_id, duration_minutes, user_id, comment, actor_role
        )
        task = self._task_service.find_task(task_id)

        if task.status == TaskStatus.DONE:
            logger.warning("Worklog conflict on DONE task=%s user_id=%s", task.issue_key, user_id)
            raise ConflictError(
                f"Нельзя списать время на завершенную задачу [{task.issue_key}]. "
                "Переведите ее в работу."
            )

        worklog_id = f"wl_{uuid.uuid4().hex[:8]}"
        updated_task, worklog = log_work_time(
            task=task,
            duration_minutes=duration_minutes,
            user_id=user_id,
            comment=safe_comment,
            worklog_id=worklog_id,
        )
        self._task_service.save_task(updated_task)
        self._worklogs[worklog_id] = worklog
        if self._storage is not None:
            self._storage.insert_worklog(worklog)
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
