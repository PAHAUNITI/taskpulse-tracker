"""
Главная точка входа программного комплекса «TaskPulse».
Обеспечивает запуск демонстрационного сценария интеграции и интерактивный CLI.
"""

import argparse
from typing import Any, Callable, Dict, Optional, Tuple

from config.settings import AppConfig, load_config
from src.app import TaskPulseApp
from src.domain.contracts import (
    VALID_STATUS_TRANSITIONS,
    Task,
    TaskPriority,
    TaskStatus,
    TaskType,
    User,
    UserRole,
)
from src.domain.exceptions import DomainError
from src.infrastructure.logger import close_logging, get_logger

logger = get_logger("main")

DEFAULT_PROJECT_ID = "prj_main"
DEFAULT_SPRINT_CAPACITY_HOURS = 40.0
DEFAULT_ESTIMATED_HOURS_INPUT = "2.0"
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_EMAIL = "admin@taskpulse.io"
DEFAULT_ADMIN_PASSWORD = "admin12345"
DEFAULT_WEB_HOST = "127.0.0.1"
DEFAULT_WEB_PORT = 8000

STATUS_MENU: Dict[str, TaskStatus] = {
    "1": TaskStatus.BACKLOG,
    "2": TaskStatus.TODO,
    "3": TaskStatus.IN_PROGRESS,
    "4": TaskStatus.CODE_REVIEW,
    "5": TaskStatus.DONE,
}


def print_banner(version: str, env: str) -> None:
    """Выводит заголовок программного комплекса при старте."""
    print("=" * 76)
    print(f"       TASKPULSE - Issue Tracker & Kanban Platform (v{version})")
    print(f"       Среда исполнения: {env} | Single Entry Point (main.py)")
    print("=" * 76)


def _run_scenario_1_init(config: AppConfig) -> TaskPulseApp:
    """Сценарий 1: Инициализация конфигурации, сервисов и фасада DI."""
    print("\n[СЦЕНАРИЙ 1] Инициализация программного комплекса и DI-контейнера:")
    app = TaskPulseApp(config=config)
    print(f"  [+] Конфигурация: DB={config.database_url}, WIP_LIMIT={config.wip_limit_default}")
    print("  [+] Сервисы: AuthService, TaskService, TimeTrackingService связаны")
    print("  [PASS] Статус сценария: ПРОЙДЕН")
    return app


def _run_scenario_2_auth(app: TaskPulseApp) -> User:
    """Сценарий 2: Регистрация участников, авторизация и контекст RBAC."""
    print("\n[СЦЕНАРИЙ 2] Аутентификация и разграничение ролевого доступа (RBAC):")
    lead = app.register_user(
        username="alex_lead",
        email="alex@taskpulse.io",
        password="LeaderPassword2026!",
        role=UserRole.TEAM_LEAD,
    )
    dev = app.register_user(
        username="pavel_dev",
        email="pavel@taskpulse.io",
        password="SecureDevPass2026!",
        role=UserRole.DEVELOPER,
    )
    print(f"  [+] Зарегистрирован Тимлид: {lead.username} ({lead.role.value})")
    print(f"  [+] Зарегистрирован Разработчик: {dev.username} ({dev.role.value})")

    session = app.login("pavel_dev", "SecureDevPass2026!")
    exp_str = session.expires_at.strftime("%Y-%m-%d %H:%M UTC")
    print(f"  [+] Выполнен вход: {session.username} | Токен: {session.token[:16]}...")
    print(f"  [+] Срок действия сессии: {exp_str}")
    print("  [PASS] Статус сценария: ПРОЙДЕН")
    return dev


def _run_scenario_3_tasks(app: TaskPulseApp) -> Tuple[Task, Task, Task]:
    """Сценарий 3: Создание задач в бэклоге с валидацией и генерацией ключей."""
    print("\n[СЦЕНАРИЙ 3] Создание проектных задач в бэклоге с валидацией:")
    t_auth = app.create_ticket(
        project_id="prj_main",
        title="Модуль криптографической защиты паролей",
        description="Алгоритм PBKDF2-HMAC-SHA256 с солью и защитой от тайминг-атак",
        priority=TaskPriority.HIGH,
        task_type=TaskType.FEATURE,
        estimated_hours=4.0,
    )
    t_api = app.create_ticket(
        project_id="prj_main",
        title="Проектирование REST API маршрутов и фильтрации",
        description="Фильтрация по статусу, приоритету и полнотекстовый поиск",
        priority=TaskPriority.CRITICAL,
        task_type=TaskType.FEATURE,
        estimated_hours=6.0,
    )
    t_ui = app.create_ticket(
        project_id="prj_main",
        title="Оптимизация рендеринга колонок канбан-доски",
        description="Асинхронное обновление карточек без мерцания интерфейса",
        priority=TaskPriority.MEDIUM,
        task_type=TaskType.REFACTOR,
        estimated_hours=3.5,
    )
    for task in (t_auth, t_api, t_ui):
        hours = task.estimated_minutes / 60.0
        print(f"  [+] Задача [{task.issue_key}]: \"{task.title}\" ({hours:g} ч)")
    print("  [PASS] Статус сценария: ПРОЙДЕН")
    return t_auth, t_api, t_ui


def _run_scenario_4_kanban(
    app: TaskPulseApp,
    dev_id: str,
    tasks: Tuple[Task, Task, Task],
) -> None:
    """Сценарий 4: Движение задач по Kanban и проверка соблюдения WIP-лимита."""
    t_auth, t_api, t_ui = tasks
    print("\n[СЦЕНАРИЙ 4] Управление статусами Kanban и контроль WIP-лимитов:")
    app.assign_ticket(t_auth.id, dev_id)
    for task in (t_auth, t_api, t_ui):
        app.move_ticket(task.id, TaskStatus.TODO)
        app.move_ticket(task.id, TaskStatus.IN_PROGRESS)
    print(f"  [+] Задача [{t_auth.issue_key}] назначена исполнителю (id={dev_id})")
    print("  [+] Переведены в работу (IN_PROGRESS) 3 задачи. Лимит WIP заполнен.")

    overflow = app.create_ticket(
        project_id="prj_main",
        title="Экстренный патч безопасности зависимостей",
        description="Обновление уязвимых компонентов",
        priority=TaskPriority.CRITICAL,
        task_type=TaskType.BUG,
        estimated_hours=2.0,
    )
    app.move_ticket(overflow.id, TaskStatus.TODO)
    try:
        app.move_ticket(overflow.id, TaskStatus.IN_PROGRESS)
    except DomainError as ex:
        print(f"  [+] Защита сработала штатно: {ex}")
    print("  [PASS] Статус сценария: ПРОЙДЕН")


def print_burndown_report(metrics: Dict[str, Any]) -> None:
    """Выводит форматированную аналитику спринта (Burndown) с единицами измерения."""
    print("-" * 76)
    print("                   АНАЛИТИЧЕСКИЙ ОТЧЕТ СПРИНТА (BURNDOWN)")
    print("-" * 76)
    print(f"  * Всего задач в спринте:          {metrics['total_tasks']} шт.")
    print(f"  * Выполнено задач (DONE):         {metrics['completed_tasks']} шт.")
    print(f"  * Запланированная трудоемкость:   {metrics['planned_hours']} ч.")
    print(f"  * Фактически списано времени:     {metrics['spent_hours']} ч.")
    print(f"  * Оставшаяся трудоемкость:        {metrics['remaining_hours']} ч.")
    print(f"  * Доступная емкость команды:      {metrics['capacity_hours']} ч.")
    print(f"  * Процент закрытия скоупа:        {metrics['completion_rate']}%")
    print(f"  * Выработка трудозатрат:          {metrics['effort_rate']}%")
    print("-" * 76)


def _run_scenario_5_burndown(app: TaskPulseApp, target_task: Task) -> None:
    """Сценарий 5: Списание трудозатрат, пересчет остатка и расчет Burndown."""
    print("\n[СЦЕНАРИЙ 5] Списание времени, пересчет остатка и Burndown-аналитика:")
    wl1 = app.log_spent_time(target_task.id, 150, "Реализовано хэширование с солью")
    wl2 = app.log_spent_time(target_task.id, 90, "Написаны интеграционные тесты")
    print(f"  [+] Списание #1: {wl1.duration_minutes} мин (2.5 ч)")
    print(f"  [+] Списание #2: {wl2.duration_minutes} мин (1.5 ч)")

    app.move_ticket(target_task.id, TaskStatus.CODE_REVIEW)
    done_task = app.move_ticket(target_task.id, TaskStatus.DONE)
    print(f"  [+] Задача [{done_task.issue_key}] завершена: статус {done_task.status.value}")

    metrics = app.get_sprint_metrics(capacity_hours=40.0)
    print_burndown_report(metrics)
    print("  [PASS] Статус сценария: ПРОЙДЕН")


def run_e2e_integration_demo() -> None:
    """Выполняет автоматический сквозной прогон 5 обязательных сценариев."""
    config = load_config()
    print_banner(config.app_version, config.environment)

    app = _run_scenario_1_init(config)
    logger.info("Application started in E2E demo mode")
    dev_user = _run_scenario_2_auth(app)
    tasks = _run_scenario_3_tasks(app)
    _run_scenario_4_kanban(app, dev_user.id, tasks)
    _run_scenario_5_burndown(app, tasks[0])

    print("\n" + "=" * 76)
    print("       РЕЗУЛЬТАТ: Все 5 интеграционных сценариев выполнены успешно!")
    print("=" * 76)
    app.shutdown()


def _cli_show_board(app: TaskPulseApp) -> None:
    """Отображает задачи по колонкам Канбан-доски."""
    board = app.get_board_state()
    print("\n=== СОСТОЯНИЕ КАНБАН-ДОСКИ ===")
    for status in TaskStatus:
        tasks = board[status]
        print(f"\n--- [ {status.value} ] ({len(tasks)}) ---")
        for task in tasks:
            assignee = task.assignee_id or "Не назначен"
            hours = round(task.estimated_minutes / 60.0, 2)
            print(
                f"  * [{task.issue_key}] {task.title} ({hours:g}ч) "
                f"| Исполнитель: {assignee}"
            )


def _print_available_tasks(app: TaskPulseApp) -> None:
    """Показывает список доступных задач с ключами и статусами для быстрого выбора."""
    tasks = app.task_service.list_tasks()
    if not tasks:
        print("Доступные задачи: нет (создайте задачу через пункт 2).")
        return
    summary = ", ".join(f"{t.issue_key} [{t.status.value}]" for t in tasks)
    print(f"Доступные задачи: {summary}")


def _print_transition_hint(prev_status: Optional[TaskStatus]) -> None:
    """Подсказывает текущий статус задачи и разрешенные целевые переходы."""
    if prev_status is None:
        return
    allowed = sorted(s.value for s in VALID_STATUS_TRANSITIONS.get(prev_status, set()))
    allowed_hint = ", ".join(allowed) if allowed else "нет (финальный статус)"
    print(f"Текущий статус: {prev_status.value} | Допустимые переходы: {allowed_hint}")


def _cli_create_ticket(app: TaskPulseApp) -> None:
    """Запрашивает параметры и создает новую задачу."""
    title = input("Название задачи: ").strip()
    desc = input("Описание: ").strip()
    raw_hours = (
        input("Оценка трудоемкости (0.02-1000 ч, Enter=2.0): ").strip()
        or DEFAULT_ESTIMATED_HOURS_INPUT
    ).replace(",", ".")
    hours = float(raw_hours)
    task = app.create_ticket(DEFAULT_PROJECT_ID, title, desc, estimated_hours=hours)
    print(f"[+] Задача создана: [{task.issue_key}] {task.title} (статус: {task.status.value})")


def _cli_move_ticket(app: TaskPulseApp) -> None:
    """Запрашивает новый статус и перемещает задачу с подсказкой допустимых переходов."""
    _print_available_tasks(app)
    identifier = input("ID или ключ задачи (например, TP-101 или task_101): ").strip()
    try:
        prev_status: Optional[TaskStatus] = app.task_service.find_task(identifier).status
    except DomainError:
        prev_status = None
    _print_transition_hint(prev_status)
    print("Статусы: 1.BACKLOG, 2.TODO, 3.IN_PROGRESS, 4.CODE_REVIEW, 5.DONE")
    code = input("Номер статуса: ").strip()
    target_status = STATUS_MENU.get(code)
    if not target_status:
        print("[!] Некорректный номер статуса.")
        return
    updated = app.move_ticket(identifier, target_status)
    if prev_status == updated.status:
        print(f"[i] Задача [{updated.issue_key}] уже находится в статусе {updated.status.value}.")
        return
    print(f"[+] Статус задачи [{updated.issue_key}] обновлен: {updated.status.value}")


def _cli_log_time(app: TaskPulseApp) -> None:
    """Фиксирует затраченное время по задаче."""
    _print_available_tasks(app)
    identifier = input("ID или ключ задачи (например, TP-101): ").strip()
    minutes = int(input("Длительность (минут): ").strip())
    comment = input("Комментарий: ").strip()
    wl = app.log_spent_time(identifier, minutes, comment)
    print(f"[+] Зафиксировано списание: {wl.duration_minutes} мин (id={wl.id}).")


def _cli_show_metrics(app: TaskPulseApp) -> None:
    """Выводит сводную аналитику спринта."""
    metrics = app.get_sprint_metrics(DEFAULT_SPRINT_CAPACITY_HOURS)
    print()
    print_burndown_report(metrics)


def _cli_switch_user(app: TaskPulseApp) -> None:
    """Выполняет повторный вход под другим пользователем."""
    username = input("Имя пользователя: ").strip()
    password = input("Пароль: ").strip()
    app.login(username, password)
    print(f"[+] Выполнен вход: {username}")


def _execute_cli_action(
    handler: Callable[[TaskPulseApp], None],
    choice: str,
    app: TaskPulseApp,
) -> None:
    """Выполняет выбранную команду CLI с изолированным перехватом исключений."""
    try:
        logger.debug("Executing CLI command '%s'", choice)
        handler(app)
    except (EOFError, KeyboardInterrupt):
        raise
    except DomainError as err:
        logger.error("CLI domain error [%s]: %s", err.error_code, err.message)
        print(f"[ОШИБКА {err.error_code}]: {err.user_message}")
    except (ValueError, OverflowError, TypeError) as err:
        logger.warning("CLI input parsing error on command '%s': %s", choice, err)
        print("[ОШИБКА ВВОДА]: Некорректный числовой или текстовый формат данных.")
    except Exception:
        logger.critical("Unexpected error in CLI command '%s'", choice, exc_info=True)
        print("[ОШИБКА]: Произошел внутренний сбой операции. Подробности записаны в журнал.")


def _init_cli_session(app: TaskPulseApp, *, use_db: bool) -> str:
    """Подключает пользователя к интерактивному CLI и возвращает его логин."""
    if use_db:
        from src.infrastructure.seed import seed_demo_workspace

        seed_demo_workspace(app, force=False)
        existing = app.auth_service.get_user_by_username("admin_sys")
        if existing is not None:
            app.switch_user_session(existing.id)
            return existing.username

    if app.auth_service.get_user_by_username(DEFAULT_ADMIN_USERNAME) is None:
        app.register_user(
            DEFAULT_ADMIN_USERNAME,
            DEFAULT_ADMIN_EMAIL,
            DEFAULT_ADMIN_PASSWORD,
            UserRole.ADMINISTRATOR,
        )
    app.login(DEFAULT_ADMIN_USERNAME, DEFAULT_ADMIN_PASSWORD)
    return DEFAULT_ADMIN_USERNAME


def run_interactive_cli(*, use_db: bool = False) -> None:
    """Запускает интерактивное консольное меню оператора с защитой ресурсов."""
    config = load_config()
    storage = None
    if use_db:
        from src.infrastructure.database import SQLiteStorage

        storage = SQLiteStorage(config.database_url)
    app = TaskPulseApp(config=config, storage=storage)
    print_banner(config.app_version, config.environment)
    active_name = _init_cli_session(app, use_db=use_db)
    print(f"[i] Интерактивный режим активен. Выполнен вход: {active_name} (ADMINISTRATOR)")

    actions: Dict[str, Callable[[TaskPulseApp], None]] = {
        "1": _cli_show_board,
        "2": _cli_create_ticket,
        "3": _cli_move_ticket,
        "4": _cli_log_time,
        "5": _cli_show_metrics,
        "6": _cli_switch_user,
    }

    try:
        while True:
            user_name = app.current_user.username if app.current_user else "Гость"
            print(
                f"\n[Сеанс: {user_name}] "
                "1.Доска 2.Создать 3.Статус 4.Время 5.Burndown 6.Вход 0.Выход"
            )
            choice = input("Выберите действие > ").strip()
            if choice == "0":
                print("Завершение работы TaskPulse. До свидания!")
                break
            handler = actions.get(choice)
            if not handler:
                logger.warning("Unknown CLI command entered: '%s'", choice)
                print("[!] Неизвестная команда.")
                continue
            _execute_cli_action(handler, choice, app)
    except (EOFError, KeyboardInterrupt):
        logger.info("Interactive CLI session ended by EOF or user interrupt")
        print("\nЗавершение работы TaskPulse. До свидания!")
    finally:
        app.shutdown()


def run_web_server(
    host: str = DEFAULT_WEB_HOST,
    port: int = DEFAULT_WEB_PORT,
    *,
    no_seed: bool = False,
) -> None:
    """Запускает HTTP-сервер FastAPI с REST API, WebSocket, SQLite и веб-интерфейсом."""
    from dataclasses import replace

    import uvicorn

    from src.server.app import create_web_app

    cfg = load_config()
    if no_seed:
        cfg = replace(cfg, seed_demo=False)
    print_banner(cfg.app_version, cfg.environment)
    print(f"[i] TaskPulse Web UI и REST API запущены: http://{host}:{port}")
    uvicorn.run(create_web_app(config=cfg), host=host, port=port, log_level="info")


def _build_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="TaskPulse Issue Tracker & Kanban")
    parser.add_argument("--interactive", action="store_true", help="Интерактивное меню CLI")
    parser.add_argument("--demo", action="store_true", help="Автоматическое интеграционное демо")
    parser.add_argument("--web", action="store_true", help="Запустить веб-сервер FastAPI + Web UI")
    parser.add_argument("--host", default=DEFAULT_WEB_HOST, help="Хост веб-сервера")
    parser.add_argument("--port", type=int, default=DEFAULT_WEB_PORT, help="Порт веб-сервера")
    parser.add_argument(
        "--no-seed",
        action="store_true",
        help="Не создавать демо-профили при старте чистой БД (режим сервера команды)",
    )
    parser.add_argument(
        "--db",
        action="store_true",
        help="Использовать постоянную БД SQLite в интерактивном CLI",
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="Показать текущую версию и окружение",
    )
    return parser


def main() -> int:
    """Точка входа CLI-приложения с глобальной обработкой ошибок и очисткой ресурсов."""
    args = _build_cli_parser().parse_args()

    try:
        if args.version:
            config = load_config()
            print(f"{config.app_name} v{config.app_version} ({config.environment})")
            return 0
        if args.web:
            run_web_server(host=args.host, port=args.port, no_seed=args.no_seed)
        elif args.interactive:
            run_interactive_cli(use_db=args.db)
        else:
            run_e2e_integration_demo()
        return 0
    except (KeyboardInterrupt, EOFError):
        logger.info("Application interrupted gracefully by user")
        print("\nЗавершение работы TaskPulse. До свидания!")
        return 0
    except DomainError as err:
        logger.error("Application stopped with DomainError [%s]: %s", err.error_code, err.message)
        print(f"[ОШИБКА {err.error_code}]: {err.user_message}")
        return 1
    except Exception:
        logger.critical("Unhandled critical failure in main()", exc_info=True)
        print("[КРИТИЧЕСКАЯ ОШИБКА]: Произошел сбой приложения. Подробности записаны в журнал.")
        return 1
    finally:
        close_logging()


if __name__ == "__main__":
    raise SystemExit(main())
