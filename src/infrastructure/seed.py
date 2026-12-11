"""
Идемпотентный инициализатор стартового рабочего пространства TaskPulse (Seed Data).
Используется при первом запуске пустой SQLite БД или по команде сброса демо-данных.
"""

from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional, Tuple

from src.domain.contracts import TaskPriority, TaskStatus, TaskType, UserRole
from src.infrastructure.collab_store import DEFAULT_SPRINT_ID

if TYPE_CHECKING:
    from src.app import TaskPulseApp

SEED_USERS: List[Tuple[str, str, str, str, UserRole, str]] = [
    (
        "usr_lead", "alex_lead", "Алексей Орлов",
        "alex@taskpulse.io", UserRole.TEAM_LEAD, "TeamLead2026!",
    ),
    (
        "usr_dev1", "pavel_dev", "Павел Коновалов",
        "pavel@taskpulse.io", UserRole.DEVELOPER, "PavelDev2026!",
    ),
    (
        "usr_dev2", "elena_qa", "Елена Соколова",
        "elena@taskpulse.io", UserRole.DEVELOPER, "ElenaQa2026!",
    ),
    (
        "usr_admin", "admin_sys", "Системный админ",
        "admin@taskpulse.io", UserRole.ADMINISTRATOR, "admin12345",
    ),
    (
        "usr_obs", "roman_obs", "Роман Владимирович",
        "roman@taskpulse.io", UserRole.OBSERVER, "Observer2026!",
    ),
]

# (title, description, type, priority, hours, assignee_id, path, worklogs[(minutes, comment)])
SEED_TASKS = [
    (
        "PBKDF2-HMAC-SHA256 модуль аутентификации и RBAC",
        "Криптостойкое хеширование паролей (100k итераций) и сверка через compare_digest.",
        TaskType.FEATURE,
        TaskPriority.CRITICAL,
        6.0,
        "usr_dev1",
        [TaskStatus.TODO, TaskStatus.IN_PROGRESS, TaskStatus.CODE_REVIEW, TaskStatus.DONE],
        [(240, "Ядро PBKDF2 + тесты"), (120, "Аудит compare_digest")],
    ),
    (
        "Строгая валидация email и защита от ReDoS",
        "Исключение '..' и граничных дефисов в локальной части и домене (BUG-008).",
        TaskType.BUG,
        TaskPriority.HIGH,
        3.0,
        "usr_dev1",
        [TaskStatus.TODO, TaskStatus.IN_PROGRESS, TaskStatus.CODE_REVIEW],
        [(120, "Регрессия BUG-008")],
    ),
    (
        "Линейный фильтр задач TaskService.filter_tasks",
        "Оптимизация каскадных проходов в один предикат, снижение сложности с 9 до 2.",
        TaskType.REFACTOR,
        TaskPriority.MEDIUM,
        4.0,
        "usr_dev1",
        [TaskStatus.TODO, TaskStatus.IN_PROGRESS],
        [(90, "Вынесен _matches_filter")],
    ),
    (
        "Контекстные подсказки CLI перед выбором статуса",
        "Отображение текущих ключей TP-XXX и допустимых переходов в интерактивном меню.",
        TaskType.FEATURE,
        TaskPriority.HIGH,
        3.0,
        "usr_dev2",
        [TaskStatus.TODO, TaskStatus.IN_PROGRESS],
        [(60, "UX подсказки меню")],
    ),
    (
        "FastAPI роутер для REST эндпоинтов Kanban",
        "Подключение маршрутов /api/tasks и /api/state поверх фасада TaskPulseApp.",
        TaskType.TASK,
        TaskPriority.HIGH,
        5.0,
        "usr_dev1",
        [TaskStatus.TODO],
        [],
    ),
    (
        "Подготовка релиза v1.0 и интеграция SQLite",
        "Единое файловое хранилище задач и синхронизация веб-интерфейса с Python API.",
        TaskType.TASK,
        TaskPriority.LOW,
        4.0,
        None,
        [],
        [],
    ),
]


def _seed_single_task(
    app: "TaskPulseApp", spec: Tuple, sprint_id: Optional[str] = DEFAULT_SPRINT_ID
) -> None:
    title, desc, t_type, prio, hours, assignee_id, path, worklogs = spec
    task = app.create_ticket(
        "prj_main", title, desc, prio, t_type, hours, sprint_id=sprint_id
    )
    if assignee_id:
        app.assign_ticket(task.id, assignee_id)
    for minutes, comment in worklogs:
        app.log_spent_time(task.id, minutes, comment)
    for step_status in path:
        app.move_ticket(task.id, step_status)


def seed_demo_workspace(app: "TaskPulseApp", *, force: bool = False) -> bool:
    """Заполняет пустое рабочее пространство демо-данными. Возвращает True при заполнении."""
    if not force and app.auth_service.list_users():
        if app.collab is not None:
            app.collab.ensure_default_sprint()
        return False

    if force:
        app.reset_all_data()

    for uid, uname, full_name, email, role, pwd in SEED_USERS:
        app.register_user(uname, email, pwd, role=role, user_id=uid, full_name=full_name)

    sprint_id = DEFAULT_SPRINT_ID
    if app.collab is not None:
        sprint = app.collab.ensure_default_sprint()
        sprint_id = sprint["id"]

    app.switch_user_session("usr_lead")
    app.set_wip_limits(3, 2)

    for spec in SEED_TASKS:
        _seed_single_task(app, spec, sprint_id=sprint_id)

    if app.collab is not None:
        app.collab.add_comment(
            "task_105",
            "usr_lead",
            "@pavel_dev После подключения cookie-сессий проверь тесты в test_web_api.",
        )
        app.collab.add_comment(
            "task_102",
            "usr_dev1",
            "Добавил защиту от '..' и граничных дефисов. Готово к Code Review.",
        )
        app.collab.add_message(
            "general",
            "usr_lead",
            "Добро пожаловать в командный канал TaskPulse! Обсуждаем задачи и правки здесь.",
        )
        app.collab.add_message(
            "general",
            "usr_dev1",
            "Привет! Задачи TP-102 и TP-105 уже в работе, прикреплю скриншоты после тестов.",
        )

    ts = datetime.now(timezone.utc).strftime("%H:%M:%S")
    app.record_audit("INFO", f"[{ts}] System initialized: SQLite + FastAPI REST API ready")
    app.record_audit("INFO", f"[{ts}] Seeded 5 RBAC profiles & 6 sprint tasks")
    return True
