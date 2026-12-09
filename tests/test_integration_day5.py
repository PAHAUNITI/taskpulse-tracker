"""
Интеграционные тесты для проверки сквозного взаимодействия модулей TaskPulse (День 5).
Проверяют корректность оркестрации компонентов Auth, Tasks, TimeTracking через фасад TaskPulseApp.
"""

import pytest

from config.settings import AppConfig
from src.app import TaskPulseApp
from src.domain.contracts import TaskPriority, TaskStatus, TaskType, UserRole
from src.domain.exceptions import (
    AuthenticationError,
    InvalidStatusTransitionError,
    PermissionDeniedError,
    ValidationError,
    WipLimitExceededError,
)


@pytest.fixture
def test_app(tmp_path) -> TaskPulseApp:
    """Фикстура для изолированного экземпляра фасада приложения."""
    config = AppConfig(
        app_name="TaskPulseTest",
        app_version="1.0.0-test",
        environment="testing",
        wip_limit_default=2,
        log_file=str(tmp_path / "integration_test.log"),
    )
    return TaskPulseApp(config=config)


class TestAppIntegrationDay5:
    """Набор интеграционных тестов для проверки 5 обязательных сценариев."""

    def test_scenario_1_initialization_and_di(self, test_app: TaskPulseApp):
        """Сценарий 1: Корректная инициализация подсистем и внедрение зависимостей."""
        assert test_app.config.app_name == "TaskPulseTest"
        assert test_app.auth_service is not None
        assert test_app.task_service is not None
        assert test_app.time_service is not None
        assert test_app.current_user is None
        assert test_app.current_session is None

    def test_scenario_2_auth_and_session_management(self, test_app: TaskPulseApp):
        """Сценарий 2: Регистрация, аутентификация и контекст сессии."""
        user = test_app.register_user(
            username="ivan_lead",
            email="ivan@test.local",
            password="StrongPassword2026!",
            role=UserRole.TEAM_LEAD,
        )
        assert user.username == "ivan_lead"
        assert user.role == UserRole.TEAM_LEAD

        # Успешный вход
        session = test_app.login("ivan_lead", "StrongPassword2026!")
        assert session.token is not None
        assert test_app.current_user is not None
        assert test_app.current_user.id == user.id

        # Ошибка при неверном пароле
        with pytest.raises(AuthenticationError):
            test_app.login("ivan_lead", "WrongPassword!")

        # Логаут
        test_app.logout()
        assert test_app.current_user is None
        assert test_app.current_session is None

    def test_scenario_3_ticket_creation_and_validation(self, test_app: TaskPulseApp):
        """Сценарий 3: Создание тикетов задач с валидацией и доменными правилами."""
        # Попытка создания без авторизации
        with pytest.raises(PermissionDeniedError):
            test_app.create_ticket("p1", "Test", "Desc", estimated_hours=2.0)

        # Авторизуемся как разработчик
        test_app.register_user("petr_dev", "petr@test.local", "DevPass2026!", UserRole.DEVELOPER)
        test_app.login("petr_dev", "DevPass2026!")

        # Успешное создание
        task = test_app.create_ticket(
            project_id="prj_alpha",
            title="Интеграция шлюза базы данных",
            description="Подключение пула соединений",
            priority=TaskPriority.HIGH,
            task_type=TaskType.FEATURE,
            estimated_hours=5.0,
        )
        assert task.issue_key.startswith("TP-")
        assert task.status == TaskStatus.BACKLOG
        assert task.estimated_minutes == 300
        assert task.remaining_minutes == 300
        assert task.spent_minutes == 0

        # Валидация: пустой заголовок
        with pytest.raises(ValidationError):
            test_app.create_ticket("p1", "", "Desc", estimated_hours=2.0)

        # Валидация: отрицательная оценка
        with pytest.raises(ValidationError):
            test_app.create_ticket("p1", "Title", "Desc", estimated_hours=-1.0)

    def test_scenario_4_kanban_flow_and_wip_limits(self, test_app: TaskPulseApp):
        """Сценарий 4: Движение по статусам Канбан-доски и соблюдение WIP-лимитов."""
        test_app.register_user("dev1", "dev1@test.local", "DevPass1!", UserRole.DEVELOPER)
        test_app.login("dev1", "DevPass1!")

        t1 = test_app.create_ticket("p1", "Task 1", "Desc 1", estimated_hours=2.0)
        t2 = test_app.create_ticket("p1", "Task 2", "Desc 2", estimated_hours=3.0)
        t3 = test_app.create_ticket("p1", "Task 3", "Desc 3", estimated_hours=1.5)

        # Недопустимый прямой переход BACKLOG -> IN_PROGRESS минуя TODO
        with pytest.raises(InvalidStatusTransitionError):
            test_app.move_ticket(t1.id, TaskStatus.IN_PROGRESS)

        # Корректный перевод t1 и t2 в IN_PROGRESS (лимит wip_limit_default=2)
        test_app.move_ticket(t1.id, TaskStatus.TODO)
        test_app.move_ticket(t1.id, TaskStatus.IN_PROGRESS)

        test_app.move_ticket(t2.id, TaskStatus.TODO)
        test_app.move_ticket(t2.id, TaskStatus.IN_PROGRESS)

        # Превышение WIP-лимита третьей задачей
        test_app.move_ticket(t3.id, TaskStatus.TODO)
        with pytest.raises(WipLimitExceededError):
            test_app.move_ticket(t3.id, TaskStatus.IN_PROGRESS)

    def test_scenario_5_time_tracking_and_burndown(self, test_app: TaskPulseApp):
        """Сценарий 5: Списание трудозатрат, пересчет прогресса и расчет Burndown."""
        test_app.register_user("dev2", "dev2@test.local", "DevPass2!", UserRole.DEVELOPER)
        test_app.login("dev2", "DevPass2!")

        task = test_app.create_ticket("p1", "Feature Auth", "Desc", estimated_hours=4.0)
        test_app.move_ticket(task.id, TaskStatus.TODO)
        test_app.move_ticket(task.id, TaskStatus.IN_PROGRESS)

        # Списание 120 минут (2 часа)
        wl = test_app.log_spent_time(task.id, 120, "Часть работы выполнена")
        assert wl.duration_minutes == 120

        # Проверяем задачу
        updated = test_app.task_service.get_task(task.id)
        assert updated.spent_minutes == 120
        assert updated.remaining_minutes == 120

        # Переводим в DONE
        test_app.move_ticket(task.id, TaskStatus.CODE_REVIEW)
        test_app.move_ticket(task.id, TaskStatus.DONE)

        # Проверяем фильтрацию
        done_tasks = test_app.filter_tickets(status=TaskStatus.DONE)
        assert len(done_tasks) == 1
        assert done_tasks[0].id == task.id

        # Проверяем Burndown метрики (задача DONE => completion_rate = 100%, effort_rate = 50%)
        metrics = test_app.get_sprint_metrics(capacity_hours=20.0)
        assert metrics["total_tasks"] == 1
        assert metrics["completed_tasks"] == 1
        assert metrics["planned_hours"] == 4.0
        assert metrics["spent_hours"] == 2.0
        assert metrics["remaining_hours"] == 2.0
        assert metrics["completion_rate"] == 100.0
        assert metrics["effort_rate"] == 50.0

    def test_additional_features(self, test_app: TaskPulseApp):
        """Проверка вспомогательных методов: назначение исполнителя, доска, фильтрация."""
        test_app.register_user("lead1", "lead1@test.local", "LeadPass1!", UserRole.TEAM_LEAD)
        dev3_user = test_app.register_user(
            "dev3", "dev3@test.local", "DevPass3!", UserRole.DEVELOPER
        )
        test_app.login("lead1", "LeadPass1!")

        task = test_app.create_ticket("p1", "Task Assignment", "Desc", estimated_hours=3.0)
        assigned = test_app.assign_ticket(task.id, dev3_user.id)
        assert assigned.assignee_id == dev3_user.id

        board = test_app.get_board_state()
        assert TaskStatus.BACKLOG in board
        assert len(board[TaskStatus.BACKLOG]) == 1

        # Поиск по подстроке
        found = test_app.filter_tickets(query="Assignment")
        assert len(found) == 1
        assert found[0].id == task.id

        not_found = test_app.filter_tickets(query="NonExisting")
        assert len(not_found) == 0

    def test_lookup_by_issue_key_and_session_security(self, tmp_path):
        """Проверка поиска по issue_key (TP-101), короткого пароля и истечения сессии."""
        app = TaskPulseApp(
            config=AppConfig(
                jwt_expiry_minutes=-1,
                password_salt_rounds=1000,
                log_file=str(tmp_path / "sec_expired.log"),
            )
        )
        with pytest.raises(ValidationError, match="6 символов"):
            app.register_user("short", "short@test.local", "123", UserRole.DEVELOPER)

        app.register_user("usr1", "u1@test.local", "ValidPass123", UserRole.DEVELOPER)
        app.login("usr1", "ValidPass123")
        with pytest.raises(PermissionDeniedError, match="истек"):
            app.create_ticket("p1", "Expired", "Desc", estimated_hours=1.0)

        active_app = TaskPulseApp(config=AppConfig(log_file=str(tmp_path / "sec_active.log")))
        active_app.register_user("usr2", "u2@test.local", "ValidPass123", UserRole.DEVELOPER)
        active_app.login("usr2", "ValidPass123")
        task = active_app.create_ticket("p1", "Key lookup", "Desc", estimated_hours=2.0)

        moved = active_app.move_ticket(task.issue_key, TaskStatus.TODO)
        assert moved.status == TaskStatus.TODO
        wl = active_app.log_spent_time(task.issue_key, 30, "Работа по ключу")
        assert wl.task_id == task.id

    def test_main_e2e_and_interactive_cli(self, monkeypatch, tmp_path, capsys):
        """Проверка безошибочного запуска демо и интерактивного меню main.py."""
        monkeypatch.setenv("LOG_FILE", str(tmp_path / "cli_demo.log"))
        from src.main import run_e2e_integration_demo, run_interactive_cli
        run_e2e_integration_demo()

        inputs = iter([
            "3", "TP-404", "2",                   # перевод при пустой доске -> подсказка + NotFound
            "2", "CLI задача", "Описание", "2",   # создать задачу TP-101
            "1",                                  # показать доску
            "3", "TP-101", "2",                   # перевод в TODO
            "4", "TP-101", "60", "Комментарий",   # списание времени
            "5",                                  # метрики Burndown
            "3", "TP-101", "3",                   # перевод в IN_PROGRESS
            "3", "TP-101", "4",                   # перевод в CODE_REVIEW
            "3", "TP-101", "5",                   # перевод в DONE
            "3", "TP-101", "99",                  # финальный статус + некорректный пункт меню
            "99",                                 # неизвестная команда
            "0",                                  # выход
        ])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        run_interactive_cli()
        captured = capsys.readouterr().out
        assert "АНАЛИТИЧЕСКИЙ ОТЧЕТ СПРИНТА (BURNDOWN)" in captured
        assert "Выработка трудозатрат:" in captured

    def test_main_cli_version_flag(self, monkeypatch, tmp_path, capsys):
        """Проверка флага --version в CLI main()."""
        monkeypatch.setenv("LOG_FILE", str(tmp_path / "version_check.log"))
        monkeypatch.setenv("APP_NAME", "TaskPulse")
        monkeypatch.setenv("APP_VERSION", "1.0.0")
        monkeypatch.setenv("APP_ENV", "production")
        monkeypatch.setattr("sys.argv", ["taskpulse", "--version"])
        from src.main import main

        exit_code = main()
        output = capsys.readouterr().out.strip()
        assert exit_code == 0
        assert output == "TaskPulse v1.0.0 (production)"

