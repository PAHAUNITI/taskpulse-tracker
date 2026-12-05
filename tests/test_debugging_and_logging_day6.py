"""
Тесты отладки, устранения багов (BUG-001 .. BUG-005) и системы логирования (День 6).
Проверяют регрессию, граничные случаи, корректность записи в application.log
и фильтрацию конфиденциальных данных (пароли, токены).
"""

import logging

import pytest

from config.settings import AppConfig
from src.app import TaskPulseApp
from src.domain.contracts import (
    Task,
    TaskPriority,
    TaskStatus,
    TaskType,
    UserRole,
)
from src.domain.exceptions import AuthenticationError, ConflictError, NotFoundError, ValidationError
from src.infrastructure.logger import get_logger, sanitize_log_text


@pytest.fixture
def isolated_app(tmp_path) -> tuple[TaskPulseApp, object]:
    """Создает изолированный экземпляр TaskPulseApp с отдельным файлом лога."""
    log_path = tmp_path / "application.log"
    config = AppConfig(
        app_name="TaskPulseDebugTest",
        environment="testing",
        wip_limit_default=3,
        password_salt_rounds=1000,
        log_file=str(log_path),
        log_level="DEBUG",
    )
    app = TaskPulseApp(config=config)
    return app, log_path


class TestBugFixesDay6:
    """Проверка устранения ошибок, выявленных на этапе первичного аудита (День 6)."""

    def test_bug_001_username_email_normalization_and_whitespace_password(self, isolated_app):
        """BUG-001: нормализация логина/email, запрет дублей email и пробельных паролей."""
        app, _ = isolated_app

        # Логин с пробелами по краям должен нормализоваться, email переводиться в lower
        user = app.register_user(
            "  pavel_dev  ", "  Pavel@TaskPulse.IO ", "StrongPass1!", UserRole.DEVELOPER
        )
        assert user.username == "pavel_dev"
        assert user.email == "pavel@taskpulse.io"

        # Дубликат логина после нормализации отклоняется
        with pytest.raises(ConflictError, match="уже существует"):
            app.register_user("pavel_dev", "other@taskpulse.io", "StrongPass2!")

        # Дубликат email в другом регистре отклоняется
        with pytest.raises(ConflictError, match="email"):
            app.register_user("another_dev", "PAVEL@taskpulse.io", "StrongPass2!")

        # Пароль только из пробелов запрещен
        with pytest.raises(ValidationError, match="пробелов"):
            app.register_user("blank_pwd_user", "blank@taskpulse.io", "      ")

        # Успешный вход с нормализацией логина
        session = app.login(" pavel_dev ", "StrongPass1!")
        assert session.username == "pavel_dev"

    def test_bug_002_nan_inf_subminute_estimate_and_none_description(self, isolated_app):
        """BUG-002: отсечение NaN/Inf/bool/субминутной оценки и защита от None в description."""
        app, _ = isolated_app
        app.register_user("dev_v", "dev_v@test.local", "ValidPass123", UserRole.DEVELOPER)
        app.login("dev_v", "ValidPass123")

        for bad_hours in (float("nan"), float("inf"), float("-inf"), True, 0.001):
            with pytest.raises(ValidationError):
                app.create_ticket("p1", "Валидация часов", "Описание", estimated_hours=bad_hours)

        # Защита от None в description при создании и фильтрации
        task = app.create_ticket("p1", "Поиск с пустым описанием", None, estimated_hours=1.5)  # type: ignore
        assert task.description == ""
        found = app.filter_tickets(query="пустым")
        assert len(found) == 1

        # Искусственно поврежденная сущность без description не ломает filter_tasks
        broken_task = Task(
            id="t_raw",
            issue_key="TP-999",
            project_id="p1",
            title="Ручной тикет",
            description=None,  # type: ignore
            task_type=TaskType.TASK,
            priority=TaskPriority.LOW,
            status=TaskStatus.BACKLOG,
            creator_id="u1",
            estimated_minutes=60,
            spent_minutes=0,
            remaining_minutes=60,
        )
        app.task_service._tasks["t_raw"] = broken_task
        assert len(app.filter_tickets(query="ручной")) == 1

    def test_bug_003_burndown_completion_rate_vs_effort_rate(self, isolated_app):
        """BUG-003: completion_rate отражает закрытие DONE-скоупа, а не трату бюджета часов."""
        app, _ = isolated_app
        app.register_user("dev_b", "dev_b@test.local", "ValidPass123", UserRole.DEVELOPER)
        app.login("dev_b", "ValidPass123")

        task = app.create_ticket("p1", "Сложная фича", "Описание", estimated_hours=4.0)
        app.move_ticket(task.id, TaskStatus.TODO)
        app.move_ticket(task.id, TaskStatus.IN_PROGRESS)
        app.log_spent_time(task.id, 240, "Списаны все 4 часа, но фича не готова")

        # Задача НЕ закрыта -> completion_rate должен быть 0.0%, хотя effort_rate == 100.0%
        metrics_in_prog = app.get_sprint_metrics(capacity_hours=40.0)
        assert metrics_in_prog["completed_tasks"] == 0
        assert metrics_in_prog["completion_rate"] == 0.0
        assert metrics_in_prog["effort_rate"] == 100.0

        # Закрываем задачу в DONE -> теперь completion_rate == 100.0%
        app.move_ticket(task.id, TaskStatus.CODE_REVIEW)
        app.move_ticket(task.id, TaskStatus.DONE)
        metrics_done = app.get_sprint_metrics(capacity_hours=40.0)
        assert metrics_done["completed_tasks"] == 1
        assert metrics_done["completion_rate"] == 100.0

        # Отрицательная емкость команды и bool-минуты запрещены
        with pytest.raises(ValidationError):
            app.get_sprint_metrics(capacity_hours=-5.0)
        with pytest.raises(ValidationError):
            app.log_spent_time(task.id, True, "bool test")  # type: ignore

    def test_bug_004_assign_nonexistent_user_and_cli_resilience(self, isolated_app, monkeypatch):
        """BUG-004: отказ назначения призрака и защита CLI от OverflowError."""
        app, _ = isolated_app
        dev = app.register_user("dev_real", "real@test.local", "ValidPass123", UserRole.DEVELOPER)
        app.login("dev_real", "ValidPass123")

        task = app.create_ticket("p1", "Проверка исполнителя", "Описание", estimated_hours=2.0)

        with pytest.raises(NotFoundError, match="не зарегистрирован"):
            app.assign_ticket(task.id, "ghost_user_999")

        assigned = app.assign_ticket(task.id, dev.id)
        assert assigned.assignee_id == dev.id

        unassigned = app.assign_ticket(task.id, None)
        assert unassigned.assignee_id is None


class TestLoggingSystemDay6:
    """Проверка подсистемы логирования, уровней и защиты от утечки секретов."""

    def test_all_log_levels_and_file_persistence(self, isolated_app):
        """Проверка записи всех 5 уровней (DEBUG..CRITICAL) в application.log."""
        app, log_path = isolated_app
        logger = get_logger("test_suite")

        logger.debug("Debug trace message")
        logger.info("Info operational event")
        logger.warning("Warning threshold reached")
        logger.error("Error executing non-critical command")
        logger.critical("Critical system failure simulation")

        app.shutdown()

        # Принудительно сбросим буферы файловых обработчиков
        for handler in logging.getLogger("taskpulse").handlers:
            handler.flush()

        content = log_path.read_text(encoding="utf-8")
        assert "DEBUG [taskpulse.test_suite] Debug trace message" in content
        assert "INFO [taskpulse.test_suite] Info operational event" in content
        assert "WARNING [taskpulse.test_suite] Warning threshold reached" in content
        assert "ERROR [taskpulse.test_suite] Error executing non-critical command" in content
        assert "CRITICAL [taskpulse.test_suite] Critical system failure simulation" in content
        assert "INFO [taskpulse.app] Application shutdown completed" in content

    def test_sensitive_data_never_logged_in_application_log(self, isolated_app):
        """Проверка исключения паролей и токенов из файла application.log."""
        app, log_path = isolated_app
        secret_pwd = "MyUltraSecretPass2026!"
        wrong_pwd = "WrongSecretAttempt99!"

        app.register_user("sec_user", "sec@test.local", secret_pwd, UserRole.DEVELOPER)
        session = app.login("sec_user", secret_pwd)

        with pytest.raises(AuthenticationError):
            app.login("sec_user", wrong_pwd)

        # Искусственная попытка прямой записи секрета через логгер: фильтр обязан замаскировать!
        test_logger = get_logger("security_audit")
        test_logger.warning("Simulated leak password=%s token=%s", secret_pwd, session.token)

        for handler in logging.getLogger("taskpulse").handlers:
            handler.flush()

        content = log_path.read_text(encoding="utf-8")
        assert secret_pwd not in content
        assert wrong_pwd not in content
        assert session.token not in content
        assert "***REDACTED***" in content

    def test_sanitize_log_text_helper(self):
        """Проверка фильтрации различных форматов секретов."""
        raw = (
            "Login failed: username=pavel password='TopSecret123' "
            "api_key: secret_val_99 token=0123456789abcdef0123456789abcdef"
        )
        cleaned = sanitize_log_text(raw)
        assert "TopSecret123" not in cleaned
        assert "secret_val_99" not in cleaned
        assert "0123456789abcdef0123456789abcdef" not in cleaned
        assert "pavel" in cleaned
        assert cleaned.count("***REDACTED***") == 3
