"""
Сервис управления задачами (Task & Kanban Engine).
"""

from dataclasses import replace
from typing import Dict, List, Optional
from src.domain.contracts import (
    Task,
    TaskPriority,
    TaskStatus,
    TaskType,
    UserRole,
    VALID_STATUS_TRANSITIONS,
    assign_task as assign_domain_task,
    create_task as create_domain_task,
    is_wip_limit_exceeded,
)
from src.domain.exceptions import (
    InvalidStatusTransitionError,
    PermissionDeniedError,
    ValidationError,
    WipLimitExceededError,
)
from src.infrastructure.logger import get_logger
from .validation import validate_task_input


logger = get_logger("tasks")


class TaskService:
    """Сервис управления жизненным циклом задач и канбан-доски."""

    def __init__(self):
        self._tasks: Dict[str, Task] = {}
        self._task_counter: int = 100
        self._wip_limits: Dict[TaskStatus, int] = {
            TaskStatus.IN_PROGRESS: 3,
            TaskStatus.CODE_REVIEW: 2,
        }

    def set_wip_limit(self, status: TaskStatus, limit: int, actor_role: UserRole) -> None:
        """Устанавливает лимит незавершенного производства (только Тимлид)."""
        if actor_role != UserRole.TEAM_LEAD and actor_role != UserRole.ADMINISTRATOR:
            raise PermissionDeniedError("Установка WIP-лимитов разрешена только Тимлиду.")
        if limit < 0:
            raise ValidationError("WIP-лимит не может быть отрицательным.")
        self._wip_limits[status] = limit

    def create_task(
        self,
        project_id: str,
        title: str,
        description: str,
        priority: TaskPriority,
        task_type: TaskType,
        estimated_hours: float,
        creator_id: str,
        actor_role: UserRole
    ) -> Task:
        """Создает задачу в бэклоге с автогенерацией уникального ключа TP-XXX."""
        if actor_role == UserRole.OBSERVER:
            logger.warning("Task creation denied for OBSERVER actor_id=%s", creator_id)
            raise PermissionDeniedError("Наблюдатель не имеет прав на создание задач.")

        try:
            validate_task_input(title, estimated_hours)
        except ValidationError as err:
            logger.warning("Invalid task input: %s", err)
            raise

        self._task_counter += 1
        issue_key = f"TP-{self._task_counter}"
        task_id = f"task_{self._task_counter}"

        task = create_domain_task(
            id=task_id,
            issue_key=issue_key,
            project_id=project_id,
            title=title.strip(),
            description=description,
            task_type=task_type,
            priority=priority,
            creator_id=creator_id,
            estimated_hours=estimated_hours,
        )
        self._tasks[task_id] = task
        logger.info("Task created: key=%s priority=%s est_min=%s", issue_key, priority.value, task.estimated_minutes)
        return task

    def get_task(self, task_id: str) -> Task:
        """Возвращает задачу по ID."""
        task = self._tasks.get(task_id)
        if not task:
            raise ValidationError(f"Задача с идентификатором '{task_id}' не найдена.")
        return task

    def find_task(self, identifier: str) -> Task:
        """Находит задачу по внутреннему ID (task_101) или по ключу (TP-101)."""
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValidationError("Идентификатор или ключ задачи не может быть пустым.")
        clean_id = identifier.strip()
        if clean_id in self._tasks:
            return self._tasks[clean_id]
        upper_key = clean_id.upper()
        for task in self._tasks.values():
            if task.issue_key.upper() == upper_key:
                return task
        logger.warning("Task lookup failed: identifier='%s'", clean_id)
        raise ValidationError(f"Задача '{identifier}' не найдена.")

    def list_tasks(self) -> List[Task]:
        """Возвращает список всех задач в системе."""
        return list(self._tasks.values())

    def save_task(self, task: Task) -> None:
        """Сохраняет обновленный иммутабельный экземпляр задачи в хранилище."""
        if task.id not in self._tasks:
            raise ValidationError(f"Невозможно сохранить несуществующую задачу '{task.id}'.")
        self._tasks[task.id] = task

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

    def move_task_status(self, task_id: str, new_status: TaskStatus, actor_role: UserRole) -> Task:
        """Перемещает карточку задачи с проверкой допустимых переходов и WIP-лимитов."""
        if actor_role == UserRole.OBSERVER:
            logger.warning("Status transition denied for OBSERVER on task=%s", task_id)
            raise PermissionDeniedError("Наблюдатель не имеет прав на смену статуса задачи.")

        task = self.find_task(task_id)
        if task.status == new_status:
            return task

        allowed = VALID_STATUS_TRANSITIONS.get(task.status, set())
        if new_status not in allowed:
            logger.warning("Invalid transition on %s: %s -> %s", task.issue_key, task.status.value, new_status.value)
            raise InvalidStatusTransitionError(
                f"Недопустимый переход из '{task.status.value}' в '{new_status.value}'."
            )

        self._ensure_wip_capacity(new_status)
        updated = replace(task, status=new_status)
        self._tasks[task.id] = updated
        logger.info("Task moved: key=%s %s -> %s", task.issue_key, task.status.value, new_status.value)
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
        logger.info("Task assigned: key=%s assignee_id=%s", task.issue_key, assignee_id)
        return updated

    def filter_tasks(
        self,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        assignee_id: Optional[str] = None,
        query: Optional[str] = None,
    ) -> List[Task]:
        """Фильтрует задачи по статусу, приоритету, исполнителю и текстовому запросу."""
        results = list(self._tasks.values())
        if status is not None:
            results = [t for t in results if t.status == status]
        if priority is not None:
            results = [t for t in results if t.priority == priority]
        if assignee_id is not None:
            results = [t for t in results if t.assignee_id == assignee_id]
        if query:
            q = query.strip().lower()
            results = [
                t for t in results
                if q in t.title.lower()
                or q in (t.description or "").lower()
                or q in t.issue_key.lower()
            ]
        return results

    def get_board(self) -> Dict[TaskStatus, List[Task]]:
        """Возвращает сгруппированные по колонкам задачи для отображения Канбан-доски."""
        board: Dict[TaskStatus, List[Task]] = {status: [] for status in TaskStatus}
        for task in self._tasks.values():
            board[task.status].append(task)
        return board
