"""
Модуль фасада приложения (Application Orchestrator & Dependency Injection).
Обеспечивает интеграцию подсистем Auth, Tasks и TimeTracking в единый контур.
"""

import logging
import uuid
from typing import Any, Dict, List, Optional

from config.settings import AppConfig, load_config
from src.domain.contracts import (
    Task,
    TaskPriority,
    TaskStatus,
    TaskType,
    User,
    UserRole,
    Worklog,
)
from src.domain.exceptions import NotFoundError, PermissionDeniedError, ValidationError
from src.infrastructure.logger import close_logging, configure_logging, get_logger
from src.modules.auth import AuthService, AuthSession
from src.modules.tasks import TaskService
from src.modules.time_tracking import TimeTrackingService, calculate_sprint_burndown

logger = get_logger("app")


class TaskPulseApp:
    """
    Фасад и оркестратор ядра системы «TaskPulse».
    Координирует взаимодействие всех программных модулей через Dependency Injection.
    """

    def __init__(
        self,
        config: Optional[AppConfig] = None,
        auth_service: Optional[AuthService] = None,
        task_service: Optional[TaskService] = None,
        time_service: Optional[TimeTrackingService] = None,
        log_file: Optional[str] = None,
    ):
        self.config: AppConfig = config or load_config()
        resolved_level = getattr(logging, self.config.log_level.upper(), logging.INFO)
        configure_logging(log_file=log_file or self.config.log_file, level=resolved_level)

        self.auth_service: AuthService = auth_service or AuthService()
        self.task_service: TaskService = task_service or TaskService()
        self.time_service: TimeTrackingService = (
            time_service or TimeTrackingService(self.task_service)
        )

        self._current_user: Optional[User] = None
        self._current_session: Optional[AuthSession] = None

        self._configure_kanban_limits()
        logger.info(
            "TaskPulseApp initialized (env=%s, wip_default=%s)",
            self.config.environment,
            self.config.wip_limit_default,
        )

    def _configure_kanban_limits(self) -> None:
        """Применяет системные лимиты незавершенного производства (WIP) из конфигурации."""
        limit = self.config.wip_limit_default
        code_review_limit = max(1, limit - 1) if limit > 0 else 0
        self.task_service.set_wip_limit(
            TaskStatus.IN_PROGRESS, limit, UserRole.ADMINISTRATOR
        )
        self.task_service.set_wip_limit(
            TaskStatus.CODE_REVIEW, code_review_limit, UserRole.ADMINISTRATOR
        )

    @property
    def current_user(self) -> Optional[User]:
        """Текущий авторизованный пользователь системы."""
        return self._current_user

    @property
    def current_session(self) -> Optional[AuthSession]:
        """Текущая активная сессия безопасности."""
        return self._current_session

    def register_user(
        self,
        username: str,
        email: str,
        password: str,
        role: UserRole = UserRole.DEVELOPER,
        user_id: Optional[str] = None,
    ) -> User:
        """Регистрирует нового пользователя в системе."""
        uid = user_id or f"usr_{uuid.uuid4().hex[:8]}"
        return self.auth_service.register_user(
            user_id=uid,
            username=username,
            email=email,
            password=password,
            role=role,
            iterations=self.config.password_salt_rounds,
        )

    def login(self, username: str, password: str) -> AuthSession:
        """Аутентифицирует пользователя и устанавливает контекст текущей сессии."""
        session = self.auth_service.authenticate(
            username,
            password,
            expiry_minutes=self.config.jwt_expiry_minutes,
        )
        user = self.auth_service.get_user(session.user_id)
        self._current_session = session
        self._current_user = user
        return session

    def logout(self) -> None:
        """Завершает текущую пользовательскую сессию."""
        if self._current_user:
            logger.info("User logged out: username=%s", self._current_user.username)
        self._current_session = None
        self._current_user = None

    def shutdown(self) -> None:
        """Корректно завершает сеанс работы ядра и освобождает ресурсы."""
        try:
            self.logout()
            logger.info("Application shutdown completed")
        finally:
            close_logging()

    def _require_auth(self) -> User:
        """Проверяет наличие и актуальность активной сессии пользователя."""
        if not self._current_user or not self._current_session:
            logger.warning("Unauthorized operation attempt blocked")
            raise PermissionDeniedError("Операция запрещена: пользователь не аутентифицирован.")
        if not self.auth_service.is_session_valid(self._current_session.token):
            username = self._current_user.username
            self.logout()
            logger.warning("Expired session rejected for username=%s", username)
            raise PermissionDeniedError("Срок действия сессии истек. Выполните повторный вход.")
        return self._current_user

    def create_ticket(
        self,
        project_id: str,
        title: str,
        description: str,
        priority: TaskPriority = TaskPriority.MEDIUM,
        task_type: TaskType = TaskType.FEATURE,
        estimated_hours: float = 1.0,
    ) -> Task:
        """Создает задачу в бэклоге от имени текущего авторизованного пользователя."""
        user = self._require_auth()
        return self.task_service.create_task(
            project_id=project_id,
            title=title,
            description=description,
            priority=priority,
            task_type=task_type,
            estimated_hours=estimated_hours,
            creator_id=user.id,
            actor_role=user.role,
        )

    def move_ticket(self, task_id: str, new_status: TaskStatus) -> Task:
        """Перемещает карточку задачи по стадиям канбан-доски с проверкой прав и WIP."""
        user = self._require_auth()
        return self.task_service.move_task_status(task_id, new_status, user.role)

    def assign_ticket(self, task_id: str, assignee_id: Optional[str]) -> Task:
        """Назначает исполнителя на тикет с проверкой его существования в AuthService."""
        user = self._require_auth()
        if assignee_id is not None:
            try:
                self.auth_service.get_user(assignee_id)
            except (NotFoundError, ValidationError) as err:
                logger.warning(
                    "Cannot assign task=%s: unknown assignee_id='%s'",
                    task_id,
                    assignee_id,
                )
                raise NotFoundError(
                    f"Невозможно назначить задачу: пользователь '{assignee_id}' "
                    "не зарегистрирован.",
                    details={"task_id": task_id, "assignee_id": assignee_id},
                ) from err
        return self.task_service.assign_task(task_id, assignee_id, user.role)

    def log_spent_time(
        self,
        task_id: str,
        duration_minutes: int,
        comment: str = "",
    ) -> Worklog:
        """Регистрирует затраченное рабочее время от имени текущего пользователя."""
        user = self._require_auth()
        return self.time_service.log_work(
            task_id=task_id,
            duration_minutes=duration_minutes,
            user_id=user.id,
            comment=comment,
            actor_role=user.role,
        )

    def get_board_state(self) -> Dict[TaskStatus, List[Task]]:
        """Возвращает текущую раскладку Канбан-доски по колонкам статусов."""
        return self.task_service.get_board()

    def filter_tickets(
        self,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        assignee_id: Optional[str] = None,
        query: Optional[str] = None,
    ) -> List[Task]:
        """Фильтрует список задач по заданным критериям."""
        return self.task_service.filter_tasks(
            status=status,
            priority=priority,
            assignee_id=assignee_id,
            query=query,
        )

    def get_sprint_metrics(self, capacity_hours: float = 40.0) -> Dict[str, Any]:
        """Рассчитывает общие метрики спринта и данные Burndown."""
        return calculate_sprint_burndown(self.task_service.list_tasks(), capacity_hours)
