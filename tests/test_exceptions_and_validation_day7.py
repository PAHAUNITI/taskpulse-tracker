"""
Тесты обработки исключительных ситуаций, иерархии исключений и валидации (День 7).
Покрывает все 8 обязательных сценариев: пустые данные, неверные типы, выход за пределы,
неверный формат, отсутствующий объект, отказ прав, внешний сбой (StorageError),
искусственно вызванное исключение с проверкой try/except/finally и сокрытия деталей.
"""

import logging
import pytest

from config.settings import AppConfig
from src.app import TaskPulseApp
from src.domain.contracts import TaskPriority, TaskStatus, TaskType, UserRole
from src.domain.exceptions import (
    AuthenticationError,
    BusinessRuleError,
    ConflictError,
    DomainError,
    InvalidStatusTransitionError,
    NotFoundError,
    PermissionDeniedError,
    StorageError,
    ValidationError,
    WipLimitExceededError,
)
from src.infrastructure.logger import configure_logging


@pytest.fixture
def safe_app(tmp_path) -> tuple[TaskPulseApp, object]:
    """Изолированный экземпляр TaskPulseApp для тестов Дня 7."""
    log_path = tmp_path / "day7_app.log"
    cfg = AppConfig(
        app_name="TaskPulseDay7",
        environment="testing",
        wip_limit_default=2,
        password_salt_rounds=1000,
        log_file=str(log_path),
        log_level="DEBUG",
    )
    return TaskPulseApp(config=cfg), log_path


class TestExceptionsAndValidationDay7:
    """Тестирование 8 обязательных сценариев обработки исключительных ситуаций."""

    def test_hierarchy_inheritance_and_safe_user_messages(self):
        """Проверка иерархии наследования и разделения message / user_message."""
        assert issubclass(ValidationError, DomainError)
        assert issubclass(NotFoundError, DomainError)
        assert issubclass(AuthenticationError, DomainError)
        assert issubclass(PermissionDeniedError, DomainError)
        assert issubclass(BusinessRuleError, DomainError)
        assert issubclass(WipLimitExceededError, BusinessRuleError)
        assert issubclass(InvalidStatusTransitionError, BusinessRuleError)
        assert issubclass(ConflictError, BusinessRuleError)
        assert issubclass(StorageError, DomainError)

        err = StorageError(
            "Internal error C:\\Windows\\System32\\secret.db",
            user_message="Временная ошибка доступа к хранилищу.",
            details={"path": "C:\\Windows\\System32\\secret.db"},
        )
        assert err.error_code == "STORAGE_ERROR"
        assert "System32" not in err.user_message
        assert "System32" in err.message

    def test_scenario_1_empty_data_rejection(self, safe_app):
        """Сценарий 1: Передача пустых данных отклоняется ValidationError."""
        app, _ = safe_app
        with pytest.raises(ValidationError, match="обязательно"):
            app.register_user("", "u@test.local", "ValidPass1")

        app.register_user("dev_empty", "dev@test.local", "ValidPass1", UserRole.DEVELOPER)
        app.login("dev_empty", "ValidPass1")
        with pytest.raises(ValidationError, match="обязательно"):
            app.create_ticket("p1", "   ", "Описание", estimated_hours=2.0)

    def test_scenario_2_wrong_type_rejection(self, safe_app):
        """Сценарий 2: Передача данных неправильного типа (int вместо str, bool вместо int)."""
        app, _ = safe_app
        with pytest.raises(ValidationError, match="должно быть строкой"):
            app.register_user(12345, "u@test.local", "ValidPass1")  # type: ignore

        app.register_user("dev_type", "devt@test.local", "ValidPass1", UserRole.DEVELOPER)
        app.login("dev_type", "ValidPass1")

        with pytest.raises(ValidationError, match="не логическим значением"):
            app.create_ticket("p1", "Валидация типа", "Описание", estimated_hours=True)  # type: ignore

        task = app.create_ticket("p1", "Обычная задача", "Описание", estimated_hours=2.0)
        with pytest.raises(ValidationError, match="не логическим значением"):
            app.log_spent_time(task.id, False, "bad type")  # type: ignore

    def test_scenario_3_out_of_bounds_values(self, safe_app):
        """Сценарий 3: Значения за допустимыми пределами длины и числовых диапазонов."""
        app, _ = safe_app
        # Слишком длинный логин (> 50 символов) и пароль (> 128 символов)
        with pytest.raises(ValidationError, match="от 3 до 50"):
            app.register_user("a" * 51, "long@test.local", "ValidPass1")
        with pytest.raises(ValidationError, match="не более 128"):
            app.register_user("valid_u", "longp@test.local", "p" * 129)

        app.register_user("dev_rng", "devr@test.local", "ValidPass1", UserRole.DEVELOPER)
        app.login("dev_rng", "ValidPass1")

        # Оценка > 1000 ч и заголовок > 200 символов
        with pytest.raises(ValidationError, match="от 0.02 до 1000.0"):
            app.create_ticket("p1", "Слишком большая оценка", "Описание", estimated_hours=1500.0)
        with pytest.raises(ValidationError, match="от 3 до 200"):
            app.create_ticket("p1", "x" * 201, "Описание", estimated_hours=2.0)

        # Длительность списания > 1440 минут (24 часа)
        task = app.create_ticket("p1", "Нормальный тикет", "Описание", estimated_hours=3.0)
        with pytest.raises(ValidationError, match="от 1 до 1440"):
            app.log_spent_time(task.id, 1500, "Больше суток")

    def test_scenario_4_invalid_format_rejection(self, safe_app):
        """Сценарий 4: Некорректный формат email и нечисловые float (NaN, Inf)."""
        app, _ = safe_app
        with pytest.raises(ValidationError, match="Некорректный адрес"):
            app.register_user("fmt_user", "bad-email-no-domain", "ValidPass1")

        app.register_user("fmt_user", "fmt@test.local", "ValidPass1", UserRole.DEVELOPER)
        app.login("fmt_user", "ValidPass1")

        for bad_num in (float("nan"), float("inf"), float("-inf")):
            with pytest.raises(ValidationError, match="конечным числом"):
                app.create_ticket("p1", "Проверка NaN", "Описание", estimated_hours=bad_num)

    def test_scenario_5_not_found_error(self, safe_app):
        """Сценарий 5: Обращение к отсутствующему объекту вызывает NotFoundError."""
        app, _ = safe_app
        app.register_user("dev_nf", "nf@test.local", "ValidPass1", UserRole.DEVELOPER)
        app.login("dev_nf", "ValidPass1")

        with pytest.raises(NotFoundError, match="не найдена"):
            app.move_ticket("TP-999", TaskStatus.TODO)

        with pytest.raises(NotFoundError, match="не найден"):
            app.auth_service.get_user("usr_missing")

    def test_scenario_6_permission_denied_and_business_conflicts(self, safe_app):
        """Сценарий 6: Недостаточно прав (OBSERVER / гость) и конфликт закрытой задачи."""
        app, _ = safe_app
        with pytest.raises(PermissionDeniedError):
            app.create_ticket("p1", "Без входа", "Описание", estimated_hours=1.0)

        app.register_user("obs_u", "obs@test.local", "ObsPass1!", UserRole.OBSERVER)
        app.login("obs_u", "ObsPass1!")
        with pytest.raises(PermissionDeniedError):
            app.create_ticket("p1", "Наблюдатель", "Описание", estimated_hours=1.0)

        # Бизнес-конфликт: нельзя списать время на задачу в DONE
        app.register_user("dev_c", "devc@test.local", "DevPass1!", UserRole.DEVELOPER)
        app.login("dev_c", "DevPass1!")
        task = app.create_ticket("p1", "Финишная задача", "Описание", estimated_hours=2.0)
        app.move_ticket(task.id, TaskStatus.TODO)
        app.move_ticket(task.id, TaskStatus.IN_PROGRESS)
        app.move_ticket(task.id, TaskStatus.CODE_REVIEW)
        app.move_ticket(task.id, TaskStatus.DONE)

        with pytest.raises(ConflictError, match="завершенную задачу"):
            app.log_spent_time(task.id, 30, "Попытка списания в DONE")

    def test_scenario_7_storage_access_error_handling(self, tmp_path):
        """Сценарий 7: Сбой доступа к внешнему файлу лога оборачивается в StorageError."""
        # Передаем директорию вместо пути к файлу, чтобы гарантированно вызвать OSError
        dir_as_file = tmp_path / "existing_dir"
        dir_as_file.mkdir()

        with pytest.raises(StorageError) as exc_info:
            configure_logging(log_file=dir_as_file, level=logging.INFO)

        assert exc_info.value.error_code == "STORAGE_ERROR"
        assert "existing_dir" not in exc_info.value.user_message

    def test_scenario_8_artificial_exception_global_handler_and_finally(self, monkeypatch, tmp_path, capsys):
        """Сценарий 8: Искусственно вызванное исключение перехватывается глобально с маскировкой деталей и очисткой ресурсов."""
        log_path = tmp_path / "global_err.log"
        monkeypatch.setenv("LOG_FILE", str(log_path))

        from src import main as app_main

        def broken_demo():
            from config.settings import load_config
            TaskPulseApp(config=load_config())
            raise RuntimeError("SECRET_INTERNAL_DB_PATH=C:\\hidden\\prod.sqlite3")

        monkeypatch.setattr(app_main, "run_e2e_integration_demo", broken_demo)
        monkeypatch.setattr("sys.argv", ["main.py"])

        exit_code = app_main.main()
        captured = capsys.readouterr()

        assert exit_code == 1
        # Технические детали НЕ утекли пользователю в консоль!
        assert "SECRET_INTERNAL_DB_PATH" not in captured.out
        assert "prod.sqlite3" not in captured.out
        assert "КРИТИЧЕСКАЯ ОШИБКА" in captured.out

        # Технические подробности и стектрейс надежно сохранились в журнале!
        log_text = log_path.read_text(encoding="utf-8")
        assert "CRITICAL [taskpulse.main] Unhandled critical failure in main()" in log_text
        assert "RuntimeError:" in log_text
        # Файловый обработчик освобожден в блоке finally
        assert logging.getLogger("taskpulse").handlers == []
