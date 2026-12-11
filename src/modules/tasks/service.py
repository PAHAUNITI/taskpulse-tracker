"""
Сервис управления задачами (Task & Kanban Engine).
"""

from dataclasses import replace
from typing import Any, Dict, List, Optional

from src.domain.contracts import (
    Task,
    TaskPriority,
    TaskStatus,
    TaskType,
    UserRole,
    is_wip_limit_exceeded,
    transition_task_status,
)
from src.domain.contracts import (
    assign_task as assign_domain_task,
)
from src.domain.contracts import (
    create_task as create_domain_task,
)
from src.domain.exceptions import (
    InvalidStatusTransitionError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
    WipLimitExceededError,
)
from src.domain.validators import (
    ensure_not_observer,
    require_non_empty_string,
    validate_number_range,
)
from src.infrastructure.logger import get_logger

from .validation import validate_task_input

logger = get_logger("tasks")

MIN_PROJECT_ID_LEN = 2
MAX_PROJECT_ID_LEN = 64
MIN_WIP_LIMIT = 0
MAX_WIP_LIMIT = 100
INITIAL_TASK_COUNTER = 100
DEFAULT_WIP_LIMITS: Dict[TaskStatus, int] = {
    TaskStatus.IN_PROGRESS: 3,
    TaskStatus.CODE_REVIEW: 2,
}


class TaskService:
    """Сервис управления жизненным циклом задач и канбан-доски."""

    def __init__(self, storage: Optional[Any] = None) -> None:
        self._storage = storage
        self._tasks: Dict[str, Task] = {}
        self._deleted_stack: List[Task] = []
        self._task_counter: int = INITIAL_TASK_COUNTER
        self._wip_limits: Dict[TaskStatus, int] = dict(DEFAULT_WIP_LIMITS)
        if self._storage is not None:
            self.reload_from_storage()

    def reload_from_storage(self) -> None:
        """Синхронизирует состояние задач, счетчика и WIP-лимитов с SQLite."""
        self._tasks.clear()
        self._deleted_stack.clear()
        self._task_counter = INITIAL_TASK_COUNTER
        self._wip_limits = dict(DEFAULT_WIP_LIMITS)
        if self._storage is None:
            return
        for task in self._storage.load_tasks():
            self._tasks[task.id] = task
        raw_counter = self._storage.get_setting("task_counter")
        if raw_counter and raw_counter.isdigit():
            self._task_counter = int(raw_counter)
        for status in TaskStatus:
            raw_limit = self._storage.get_setting(f"wip_{status.value}")
            if raw_limit is not None and raw_limit.isdigit():
                self._wip_limits[status] = int(raw_limit)

    def set_wip_limit(
        self, status: TaskStatus, limit: int, actor_role: UserRole
    ) -> None:
        """Устанавливает лимит незавершенного производства (только Тимлид)."""
        if actor_role not in (UserRole.TEAM_LEAD, UserRole.ADMINISTRATOR):
            raise PermissionDeniedError(
                "Установка WIP-лимитов разрешена только Тимлиду."
            )
        if not isinstance(status, TaskStatus):
            raise ValidationError("Некорректный статус для WIP-лимита.")
        valid_limit = int(
            validate_number_range(
                limit,
                "WIP-лимит",
                min_value=MIN_WIP_LIMIT,
                max_value=MAX_WIP_LIMIT,
                integer_only=True,
            )
        )
        self._wip_limits[status] = valid_limit
        if self._storage is not None:
            self._storage.set_setting(f"wip_{status.value}", str(valid_limit))

    def create_task(
        self,
        project_id: str,
        title: str,
        description: str,
        priority: TaskPriority,
        task_type: TaskType,
        estimated_hours: float,
        creator_id: str,
        actor_role: UserRole,
        sprint_id: Optional[str] = None,
    ) -> Task:
        """Создает задачу в бэклоге с автогенерацией уникального ключа TP-XXX."""
        ensure_not_observer(
            actor_role,
            "создание задач",
            logger=logger,
            log_context=f"actor_id={creator_id}",
        )

        if not isinstance(priority, TaskPriority) or not isinstance(
            task_type, TaskType
        ):
            raise ValidationError("Некорректный тип или приоритет задачи.")

        try:
            clean_project = require_non_empty_string(
                project_id,
                "ID проекта",
                min_len=MIN_PROJECT_ID_LEN,
                max_len=MAX_PROJECT_ID_LEN,
            )
            clean_title, valid_hours, clean_desc = validate_task_input(
                title, estimated_hours, description
            )
        except ValidationError as err:
            logger.warning("Invalid task input: %s", err.message)
            raise

        self._task_counter += 1
        issue_key = f"TP-{self._task_counter}"
        task_id = f"task_{self._task_counter}"

        task = create_domain_task(
            id=task_id,
            issue_key=issue_key,
            project_id=clean_project,
            title=clean_title,
            description=clean_desc,
            task_type=task_type,
            priority=priority,
            creator_id=creator_id,
            estimated_hours=valid_hours,
            sprint_id=sprint_id,
        )
        self._tasks[task_id] = task
        if self._storage is not None:
            self._storage.upsert_task(task)
            self._storage.set_setting("task_counter", str(self._task_counter))
        logger.info(
            "Task created: key=%s priority=%s est_min=%s",
            issue_key,
            priority.value,
            task.estimated_minutes,
        )
        return task

    def get_task(self, task_id: str) -> Task:
        """Возвращает задачу по ID."""
        clean_id = require_non_empty_string(task_id, "ID задачи", min_len=1, max_len=64)
        task = self._tasks.get(clean_id)
        if not task:
            raise NotFoundError(f"Задача с идентификатором '{clean_id}' не найдена.")
        return task

    def find_task(self, identifier: str) -> Task:
        """Находит задачу по внутреннему ID (task_101) или по ключу (TP-101)."""
        clean_id = require_non_empty_string(identifier, "ID или ключ задачи", min_len=1, max_len=64)
        if clean_id in self._tasks:
            return self._tasks[clean_id]
        upper_key = clean_id.upper()
        for task in self._tasks.values():
            if task.issue_key.upper() == upper_key:
                return task
        logger.warning("Task lookup failed: identifier='%s'", clean_id)
        raise NotFoundError(f"Задача '{clean_id}' не найдена.")

    def list_tasks(self) -> List[Task]:
        """Возвращает список всех задач в системе."""
        return list(self._tasks.values())

    def save_task(self, task: Task) -> None:
        """Сохраняет обновленный иммутабельный экземпляр задачи в хранилище."""
        if task.id not in self._tasks:
            raise NotFoundError(f"Невозможно сохранить несуществующую задачу '{task.id}'.")
        self._tasks[task.id] = task
        if self._storage is not None:
            self._storage.upsert_task(task)

    def get_tasks_by_status(self, status: TaskStatus) -> List[Task]:
        """Возвращает список задач в определенном статусе."""
        return [t for t in self._tasks.values() if t.status == status]

    def _ensure_wip_capacity(self, target_status: TaskStatus) -> None:
        """Проверяет соблюдение лимита незавершенного производства для целевой колонки."""
        limit = self._wip_limits.get(target_status, 0)
        if limit <= 0:
            return
        tasks_in_col = self.get_tasks_by_status(target_status)
        if is_wip_limit_exceeded(tasks_in_col, limit):
            logger.warning("WIP limit exceeded for column=%s limit=%s", target_status.value, limit)
            raise WipLimitExceededError(
                f"Превышен WIP-лимит для колонки '{target_status.value}' "
                f"(лимит: {limit}, текущих задач: {len(tasks_in_col)})."
            )

    def move_task_status(
        self, task_id: str, new_status: TaskStatus, actor_role: UserRole
    ) -> Task:
        """Перемещает карточку задачи с проверкой допустимых переходов и WIP-лимитов."""
        ensure_not_observer(
            actor_role,
            "смену статуса задачи",
            logger=logger,
            log_context=f"task={task_id}",
        )

        task = self.find_task(task_id)
        if task.status == new_status:
            return task

        try:
            updated = transition_task_status(task, new_status, actor_role)
        except ValueError as err:
            logger.warning(
                "Invalid transition on %s: %s -> %s",
                task.issue_key,
                task.status.value,
                new_status.value,
            )
            raise InvalidStatusTransitionError(
                f"Недопустимый переход из '{task.status.value}' в '{new_status.value}'."
            ) from err

        self._ensure_wip_capacity(new_status)
        self._tasks[task.id] = updated
        if self._storage is not None:
            self._storage.upsert_task(updated)
        logger.info(
            "Task moved: key=%s %s -> %s",
            task.issue_key,
            task.status.value,
            new_status.value,
        )
        return updated

    def assign_task(self, task_id: str, assignee_id: Optional[str], actor_role: UserRole) -> Task:
        """Назначает исполнителя задачи."""
        task = self.find_task(task_id)
        try:
            updated = assign_domain_task(task, assignee_id, actor_role)
        except PermissionError as err:
            logger.warning("Assign denied on %s for role=%s", task.issue_key, actor_role.value)
            raise PermissionDeniedError(str(err)) from err
        self._tasks[task.id] = updated
        if self._storage is not None:
            self._storage.upsert_task(updated)
        logger.info("Task assigned: key=%s assignee_id=%s", task.issue_key, assignee_id)
        return updated

    def claim_task(self, task_id: str, actor_id: str, actor_role: UserRole) -> Task:
        """Позволяет разработчику или лиду взять свободную задачу на себя."""
        ensure_not_observer(actor_role, "взятие задачи в работу", logger=logger)
        task = self.find_task(task_id)
        if task.assignee_id and task.assignee_id != actor_id and actor_role == UserRole.DEVELOPER:
            raise PermissionDeniedError(
                "Задача уже назначена на другого участника. Обратитесь к Team Lead."
            )
        updated = replace(task, assignee_id=actor_id)
        self._tasks[task.id] = updated
        if self._storage is not None:
            self._storage.upsert_task(updated)
        logger.info("Task claimed: key=%s by user_id=%s", task.issue_key, actor_id)
        return updated

    def assign_sprint(
        self, task_id: str, sprint_id: Optional[str], actor_role: UserRole
    ) -> Task:
        """Привязывает задачу к указанному спринту."""
        ensure_not_observer(actor_role, "перенос задачи в спринт", logger=logger)
        task = self.find_task(task_id)
        updated = replace(task, sprint_id=sprint_id)
        self._tasks[task.id] = updated
        if self._storage is not None:
            self._storage.upsert_task(updated)
        return updated

    def delete_task(self, task_id: str, actor_role: UserRole) -> Task:
        """Удаляет задачу (мягко в БД для поддержки Undo) с проверкой прав RBAC."""
        ensure_not_observer(
            actor_role, "удаление задачи", logger=logger, log_context=f"t={task_id}"
        )
        task = self.find_task(task_id)
        del self._tasks[task.id]
        self._deleted_stack.append(task)
        if self._storage is not None:
            self._storage.soft_delete_task(task.id)
        return task

    def restore_last_deleted(self, actor_role: UserRole) -> Optional[Task]:
        """Восстанавливает последнюю удаленную задачу из буфера Undo."""
        ensure_not_observer(actor_role, "восстановление задачи", logger=logger)
        if not self._deleted_stack:
            return None
        task = self._deleted_stack.pop()
        if self._storage is not None:
            restored = self._storage.restore_task(task.id)
            if restored is not None:
                task = restored
        self._tasks[task.id] = task
        return task

    @staticmethod
    def _matches_filter(
        task: Task,
        status: Optional[TaskStatus],
        priority: Optional[TaskPriority],
        assignee_id: Optional[str],
        clean_query: str,
    ) -> bool:
        """Проверяет соответствие одной задачи заданным параметрам поиска."""
        if status is not None and task.status != status:
            return False
        if priority is not None and task.priority != priority:
            return False
        if assignee_id is not None and task.assignee_id != assignee_id:
            return False
        if not clean_query:
            return True
        return (
            clean_query in task.title.lower()
            or clean_query in (task.description or "").lower()
            or clean_query in task.issue_key.lower()
        )

    def filter_tasks(
        self,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        assignee_id: Optional[str] = None,
        query: Optional[str] = None,
    ) -> List[Task]:
        """Фильтрует задачи за один линейный проход по всем активным критериям."""
        clean_query = query.strip().lower() if query else ""
        return [
            t
            for t in self._tasks.values()
            if self._matches_filter(t, status, priority, assignee_id, clean_query)
        ]

    def get_board(self) -> Dict[TaskStatus, List[Task]]:
        """Возвращает сгруппированные по колонкам задачи для отображения Канбан-доски."""
        board: Dict[TaskStatus, List[Task]] = {status: [] for status in TaskStatus}
        for task in self._tasks.values():
            board[task.status].append(task)
        return board
