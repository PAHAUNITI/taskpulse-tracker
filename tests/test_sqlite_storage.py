"""
Модульные и интеграционные тесты постоянного хранилища SQLiteStorage и сохранности данных.
"""

from src.app import TaskPulseApp
from src.domain.contracts import TaskPriority, TaskStatus, TaskType, UserRole
from src.infrastructure.database import SQLiteStorage


def test_sqlite_persists_users_tasks_worklogs_and_wip_across_restarts(tmp_path):
    """Данные и настройки WIP сохраняются на диске и доступны после перезапуска TaskPulseApp."""
    db_path = tmp_path / "taskpulse_test.db"
    db_url = f"sqlite:///{db_path}"
    log_path = str(tmp_path / "app.log")

    storage1 = SQLiteStorage(db_url)
    app1 = TaskPulseApp(storage=storage1, log_file=log_path)
    lead = app1.register_user(
        "lead_one",
        "lead@example.com",
        "StrongPass123!",
        role=UserRole.TEAM_LEAD,
        full_name="Тестовый Лид",
    )
    app1.login("lead_one", "StrongPass123!")
    app1.set_wip_limits(5, 4)

    task = app1.create_ticket(
        "prj_main",
        "Синхронизация БД",
        "Проверка записи на диск",
        priority=TaskPriority.HIGH,
        task_type=TaskType.FEATURE,
        estimated_hours=4.0,
    )
    app1.assign_ticket(task.id, lead.id)
    app1.move_ticket(task.id, TaskStatus.TODO)
    app1.move_ticket(task.id, TaskStatus.IN_PROGRESS)
    app1.log_spent_time(task.id, 90, "Настроен WAL и схема SQLite")
    app1.shutdown()

    storage2 = SQLiteStorage(db_url)
    app2 = TaskPulseApp(storage=storage2, log_file=log_path)
    session = app2.login("lead_one", "StrongPass123!")
    assert session.user_id == lead.id
    assert app2.current_user.full_name == "Тестовый Лид"

    loaded_task = app2.task_service.find_task("TP-101")
    assert loaded_task.status == TaskStatus.IN_PROGRESS
    assert loaded_task.assignee_id == lead.id
    assert loaded_task.spent_minutes == 90
    assert loaded_task.remaining_minutes == 150
    assert app2.task_service._wip_limits[TaskStatus.IN_PROGRESS] == 5
    assert app2.task_service._wip_limits[TaskStatus.CODE_REVIEW] == 4

    next_task = app2.create_ticket("prj_main", "Вторая задача", "Счетчик не сбросился")
    assert next_task.issue_key == "TP-102"
    app2.shutdown()


def test_sqlite_soft_delete_restore_and_sqli_parameterization(tmp_path):
    """Мягкое удаление и восстановление работают через SQLite; SQL-инъекции безопасны."""
    db_url = f"sqlite:///{tmp_path / 'sec.db'}"
    log_path = str(tmp_path / "sec.log")
    storage = SQLiteStorage(db_url)
    app = TaskPulseApp(storage=storage, log_file=log_path)

    app.register_user("dev_sec", "dev@sec.io", "DevPass2026!", role=UserRole.DEVELOPER)
    app.login("dev_sec", "DevPass2026!")

    sqli_title = "Задача '; DROP TABLE tasks; --"
    task = app.create_ticket("prj_main", sqli_title, "Проверка параметризации SQL")
    app.log_spent_time(task.id, 30, "Комментарий до удаления")

    removed = app.delete_ticket(task.id)
    assert removed.id == task.id
    assert app.task_service.list_tasks() == []
    assert app.time_service.list_worklogs() == []

    restored = app.restore_deleted_ticket()
    assert restored is not None
    assert restored.title == sqli_title
    assert len(app.task_service.list_tasks()) == 1
    assert len(app.time_service.list_worklogs()) == 1
    app.shutdown()


def test_cli_db_mode_shares_sqlite_with_web(monkeypatch, tmp_path, capsys):
    """CLI --interactive --db видит задачи и сохраняет изменения в общую SQLite БД."""
    db_file = tmp_path / "shared.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("LOG_FILE", str(tmp_path / "shared.log"))

    from src.main import run_interactive_cli

    inputs = iter(["1", "2", "Из CLI в общую БД", "Описание", "3.0", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    run_interactive_cli(use_db=True)
    out = capsys.readouterr().out
    assert "TP-101" in out
    assert "[+] Задача создана: [TP-107]" in out

    storage_check = SQLiteStorage(f"sqlite:///{db_file}")
    check_app = TaskPulseApp(storage=storage_check, log_file=str(tmp_path / "shared2.log"))
    assert check_app.task_service.find_task("TP-107").title == "Из CLI в общую БД"
    check_app.shutdown()
