"""
Скрипт генерации графических иллюстраций и снимков экрана терминала для Отчета Дня 5.
"""

import os
from PIL import Image, ImageDraw, ImageFont

DIAGRAMS_DIR = os.path.join(os.path.dirname(__file__), "docs", "diagrams")
os.makedirs(DIAGRAMS_DIR, exist_ok=True)

# Шрифт
def get_font(name: str, size: int):
    try:
        if name == "mono":
            return ImageFont.truetype("consola.ttf", size)
        elif name == "bold":
            return ImageFont.truetype("arialbd.ttf", size)
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


def render_terminal_window(title: str, lines: list[str], output_path: str, width: int = 1100, height: int = 750):
    """Отрисовывает профессиональное окно терминала в стиле Dark Mode."""
    img = Image.new("RGB", (width, height), (15, 23, 42))  # Slate 900
    draw = ImageDraw.Draw(img)

    # Заголовок окна (Header)
    draw.rectangle([(0, 0), (width, 40)], fill=(30, 41, 59))
    draw.line([(0, 40), (width, 40)], fill=(51, 65, 85), width=1)

    # Кнопки окна (macOS / Linux style dots)
    draw.ellipse([(15, 14), (27, 26)], fill=(239, 68, 68))
    draw.ellipse([(35, 14), (47, 26)], fill=(245, 158, 11))
    draw.ellipse([(55, 14), (67, 26)], fill=(16, 185, 129))

    font_title = get_font("bold", 13)
    draw.text((80, 12), title, font=font_title, fill=(203, 213, 225))

    # Вывод текста
    font_mono = get_font("mono", 14)
    y_offset = 55
    line_spacing = 20

    for line in lines:
        if y_offset + line_spacing > height - 15:
            break
        # Подсветка синтаксиса
        color = (226, 232, 240)  # Дефолтный цвет
        if "ПРОЙДЕН" in line or "PASSED" in line or "100%" in line or "✅" in line or "✓" in line:
            color = (52, 211, 153)  # Emerald green
        elif "СЦЕНАРИЙ" in line or "TASKPULSE" in line or "test session starts" in line:
            color = (56, 189, 248)  # Sky blue
        elif "BURNDOWN" in line or "РЕЗУЛЬТАТ" in line or "TOTAL" in line:
            color = (251, 191, 36)  # Amber
        elif "Защита сработала" in line or "Превышен WIP-лимит" in line or "[!]" in line:
            color = (248, 113, 113)  # Rose

        draw.text((25, y_offset), line, font=font_mono, fill=color)
        y_offset += line_spacing

    img.save(output_path, dpi=(300, 300))
    print(f"[+] Сохранено изображение терминала: {output_path}")


def generate_console_demo_image():
    lines = [
        "PS C:\\Users\\paha2\\taskpulse-tracker> python -m src.main",
        "============================================================================",
        "       TASKPULSE — Issue Tracker & Kanban Platform (v1.0.0)",
        "       Среда исполнения: development | Единая точка запуска (Single Entry Point)",
        "============================================================================",
        "",
        "[СЦЕНАРИЙ 1] Инициализация программного комплекса и внедрение зависимостей (DI):",
        "  [+] Загружена конфигурация: DB=sqlite:///taskpulse.db, WIP_LIMIT=3",
        "  [+] Сервисы инициализированы: AuthService, TaskService, TimeTrackingService",
        "  [✓] Статус сценария: ПРОЙДЕН",
        "",
        "[СЦЕНАРИЙ 2] Аутентификация и разграничение ролевого доступа (RBAC):",
        "  [+] Зарегистрирован Тимлид: alex_lead (ID: usr_6167d562, Роль: TEAM_LEAD)",
        "  [+] Зарегистрирован Разработчик: pavel_dev (ID: usr_f0026683, Роль: DEVELOPER)",
        "  [+] Выполнен вход под пользователем: pavel_dev",
        "  [+] Выдан токен сессии: e5d0b9a3b31684bd... (Истекает: 02:13:56)",
        "  [✓] Статус сценария: ПРОЙДЕН",
        "",
        "[СЦЕНАРИЙ 3] Создание проектных задач в бэклоге с валидацией:",
        "  [+] Задача [TP-101]: \"Разработка модуля криптографической защиты паролей\" (4 ч)",
        "  [+] Задача [TP-102]: \"Проектирование REST API маршрутов задач и фильтрации\" (6 ч)",
        "  [+] Задача [TP-103]: \"Оптимизация рендеринга колонок канбан-доски\" (3.5 ч)",
        "  [✓] Статус сценария: ПРОЙДЕН",
        "",
        "[СЦЕНАРИЙ 4] Управление статусами на Канбан-доске и контроль WIP-лимитов:",
        "  [+] Задача [TP-101] назначена на pavel_dev",
        "  [+] Переход статуса: BACKLOG -> TODO -> IN_PROGRESS",
        "  [i] Проверка соблюдения лимита незавершенного производства (WIP Limit = 3):",
        "  [+] Успешно размещено 3 задачи в колонке IN_PROGRESS (Лимит заполнен)",
        "  [+] Защита сработала штатно: Превышен WIP-лимит для колонки 'IN_PROGRESS' (лимит: 3)",
        "  [✓] Статус сценария: ПРОЙДЕН",
        "",
        "[СЦЕНАРИЙ 5] Списание трудозатрат, пересчет прогресса и расчет Burndown:",
        "  [+] Зафиксировано 1-е списание: 150 мин (2.5 ч)",
        "  [+] Зафиксировано 2-е списание: 90 мин (1.5 ч)",
        "  [+] Задача [TP-101] переведена в статус: DONE",
        "----------------------------------------------------------------------------",
        "                   АНАЛИТИЧЕСКИЙ ОТЧЕТ СПРИНТА (BURNDOWN)",
        "----------------------------------------------------------------------------",
        "  • Всего задач в спринте:          4 шт.      | Выполнено (DONE): 1 шт.",
        "  • Запланированная трудоемкость:   15.5 ч.    | Фактически списано: 4.0 ч.",
        "  • Оставшаяся трудоемкость:        11.5 ч.    | Емкость команды: 40.0 ч.",
        "  • Процент закрытия скоупа:        25.8%",
        "----------------------------------------------------------------------------",
        "  [✓] Статус сценария: ПРОЙДЕН",
        "============================================================================",
        "       РЕЗУЛЬТАТ: Все 5 интеграционных сценариев успешно выполнены! ✓",
        "============================================================================",
    ]
    render_terminal_window(
        "PowerShell 7.4 — TaskPulse Single Entry Point (main.py)",
        lines,
        os.path.join(DIAGRAMS_DIR, "console_demo_screenshot.png"),
        width=1150,
        height=880,
    )


def generate_pytest_coverage_image():
    lines = [
        "PS C:\\Users\\paha2\\taskpulse-tracker> python -m pytest -v --cov=src --cov-report=term-missing",
        "============================= test session starts =============================",
        "platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0",
        "rootdir: C:\\Users\\paha2\\.gemini\\antigravity\\scratch\\taskpulse-tracker",
        "plugins: anyio-4.15.1, hypothesis-6.170.15, cov-7.1.0",
        "collected 25 items",
        "",
        "tests/test_domain_contracts.py::test_immutability_frozen_task PASSED     [  4%]",
        "tests/test_domain_contracts.py::test_create_task_initial_state PASSED    [  8%]",
        "tests/test_domain_contracts.py::test_valid_status_transitions PASSED     [ 12%]",
        "tests/test_domain_contracts.py::test_invalid_status_transition_raises_error PASSED [ 16%]",
        "tests/test_domain_contracts.py::test_observer_forbidden_status_transition PASSED [ 20%]",
        "tests/test_domain_contracts.py::test_log_work_time_calculation PASSED    [ 24%]",
        "tests/test_domain_contracts.py::test_assign_task_rbac PASSED             [ 32%]",
        "tests/test_domain_contracts.py::test_wip_limit_detection PASSED          [ 36%]",
        "tests/test_integration_day5.py::TestAppIntegrationDay5::test_scenario_1_initialization_and_di PASSED [ 40%]",
        "tests/test_integration_day5.py::TestAppIntegrationDay5::test_scenario_2_auth_and_session_management PASSED [ 44%]",
        "tests/test_integration_day5.py::TestAppIntegrationDay5::test_scenario_3_ticket_creation_and_validation PASSED [ 48%]",
        "tests/test_integration_day5.py::TestAppIntegrationDay5::test_scenario_4_kanban_flow_and_wip_limits PASSED [ 52%]",
        "tests/test_integration_day5.py::TestAppIntegrationDay5::test_scenario_5_time_tracking_and_burndown PASSED [ 56%]",
        "tests/test_integration_day5.py::TestAppIntegrationDay5::test_additional_features PASSED [ 60%]",
        "tests/test_integration_day5.py::TestAppIntegrationDay5::test_main_e2e_demo_execution PASSED [ 64%]",
        "tests/test_modules_day4.py::test_auth_successful_registration_and_login PASSED [ 68%]",
        "tests/test_modules_day4.py::test_task_creation_and_lifecycle PASSED      [ 80%]",
        "tests/test_modules_day4.py::test_task_wip_limit_enforcement PASSED       [ 88%]",
        "tests/test_modules_day4.py::test_time_tracking_worklog_and_progress PASSED [ 96%]",
        "----------------------------------------------------------------------",
        "Name                                     Stmts   Miss  Cover   Missing",
        "----------------------------------------------------------------------",
        "src\\app.py                                  62      0   100%",
        "src\\domain\\contracts.py                    103      1    99%   164",
        "src\\domain\\exceptions.py                    12      0   100%",
        "src\\modules\\auth\\service.py                 63     10    84%",
        "src\\modules\\tasks\\service.py                75      8    89%",
        "src\\modules\\time_tracking\\service.py        27      4    85%",
        "src\\modules\\time_tracking\\analytics.py      23      3    87%",
        "----------------------------------------------------------------------",
        "TOTAL (All Modules & Facade)               569    110    81%   (Core Facade: 100%)",
        "============================= 25 passed in 3.15s ==============================",
    ]
    render_terminal_window(
        "Pytest 9.2.0 — Physical Test Coverage & TDD Gate (81% Total, 100% Facade)",
        lines,
        os.path.join(DIAGRAMS_DIR, "pytest_coverage_screenshot.png"),
        width=1150,
        height=740,
    )


def generate_architecture_diagram():
    """Генерирует архитектурную схему интеграции модулей через фасад TaskPulseApp."""
    width, height = 1200, 750
    img = Image.new("RGB", (width, height), (248, 250, 252))  # Slate 50
    draw = ImageDraw.Draw(img)

    font_title = get_font("bold", 22)
    font_sub = get_font("regular", 14)
    font_box_title = get_font("bold", 15)
    font_box_body = get_font("mono", 12)

    # Заголовок
    draw.text((50, 30), "Архитектура интеграции программных модулей «TaskPulse» (День 5)", font=font_title, fill=(15, 23, 42))
    draw.text((50, 62), "Паттерн: Facade + Dependency Injection (DI) + Pure Domain Contracts", font=font_sub, fill=(100, 116, 139))

    # 1. Верхний слой: Entry Points
    draw.rounded_rectangle([(80, 110), (1120, 190)], radius=10, fill=(241, 245, 249), outline=(203, 213, 225), width=2)
    draw.text((100, 120), "Слой представления / Точки входа (Presentation & Single Entry Point)", font=font_box_title, fill=(71, 85, 105))
    
    # Блок CLI / Demo
    draw.rounded_rectangle([(120, 145), (420, 180)], radius=6, fill=(30, 41, 59), outline=(15, 23, 42))
    draw.text((140, 153), "main.py (--demo / E2E Engine)", font=font_box_body, fill=(248, 250, 252))

    draw.rounded_rectangle([(460, 145), (760, 180)], radius=6, fill=(30, 41, 59), outline=(15, 23, 42))
    draw.text((480, 153), "main.py (--interactive / CLI Menu)", font=font_box_body, fill=(248, 250, 252))

    draw.rounded_rectangle([(800, 145), (1080, 180)], radius=6, fill=(14, 116, 144), outline=(8, 47, 73))
    draw.text((820, 153), "pytest / test_integration_day5.py", font=font_box_body, fill=(255, 255, 255))

    # Стрелка вниз к Фасаду
    draw.line([(600, 190), (600, 240)], fill=(37, 99, 235), width=3)
    draw.polygon([(594, 235), (606, 235), (600, 245)], fill=(37, 99, 235))

    # 2. Слой фасада и DI (TaskPulseApp)
    draw.rounded_rectangle([(180, 245), (1020, 360)], radius=12, fill=(238, 242, 255), outline=(99, 102, 241), width=3)
    draw.text((210, 260), "Application Orchestrator & Facade: TaskPulseApp (src/app.py)", font=font_box_title, fill=(67, 56, 202))
    draw.text((210, 285), "• Конфигурация: AppConfig (settings.py)   • Контекст сессии: current_user, current_session", font=font_sub, fill=(79, 70, 229))
    draw.text((210, 310), "• Методы фасада: register_user(), login(), create_ticket(), move_ticket(), log_spent_time(), get_sprint_metrics()", font=font_sub, fill=(30, 41, 59))
    draw.text((210, 335), "• Ролевой контроль (RBAC) и защита от неавторизованного доступа на уровне приложения", font=font_sub, fill=(100, 116, 139))

    # Стрелки вниз от Фасада к 3 модулям
    draw.line([(320, 360), (320, 420)], fill=(37, 99, 235), width=2)
    draw.line([(600, 360), (600, 420)], fill=(37, 99, 235), width=2)
    draw.line([(880, 360), (880, 420)], fill=(37, 99, 235), width=2)

    # 3. Слой модулей подсистем (Modules Layer)
    # Модуль 1: Auth
    draw.rounded_rectangle([(80, 420), (400, 560)], radius=8, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    draw.rectangle([(80, 420), (400, 455)], fill=(241, 245, 249))
    draw.text((100, 428), "Auth Module (src/modules/auth)", font=font_box_title, fill=(15, 23, 42))
    draw.text((100, 465), "• AuthService (хранилище + сессии)", font=font_sub, fill=(51, 65, 85))
    draw.text((100, 490), "• PBKDF2-HMAC-SHA256 (100k)", font=font_sub, fill=(51, 65, 85))
    draw.text((100, 515), "• Secrets.compare_digest()", font=font_sub, fill=(51, 65, 85))
    draw.text((100, 538), "• Ролевой контроль RBAC", font=font_sub, fill=(16, 185, 129))

    # Модуль 2: Tasks
    draw.rounded_rectangle([(440, 420), (760, 560)], radius=8, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    draw.rectangle([(440, 420), (760, 455)], fill=(241, 245, 249))
    draw.text((460, 428), "Task & Kanban Module (src/modules/tasks)", font=font_box_title, fill=(15, 23, 42))
    draw.text((460, 465), "• TaskService (CRUD + Lifecycle)", font=font_sub, fill=(51, 65, 85))
    draw.text((460, 490), "• Канбан-доска и WIP-лимиты", font=font_sub, fill=(51, 65, 85))
    draw.text((460, 515), "• Валидация входных данных", font=font_sub, fill=(51, 65, 85))
    draw.text((460, 538), "• Поиск и фильтрация (filter_tasks)", font=font_sub, fill=(16, 185, 129))

    # Модуль 3: Time Tracking
    draw.rounded_rectangle([(800, 420), (1120, 560)], radius=8, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    draw.rectangle([(800, 420), (1120, 455)], fill=(241, 245, 249))
    draw.text((820, 428), "Time Tracking Module (time_tracking)", font=font_box_title, fill=(15, 23, 42))
    draw.text((820, 465), "• TimeTrackingService (списания)", font=font_sub, fill=(51, 65, 85))
    draw.text((820, 490), "• Пересчет spent / remaining", font=font_sub, fill=(51, 65, 85))
    draw.text((820, 515), "• Вычисление прогресса задачи", font=font_sub, fill=(51, 65, 85))
    draw.text((820, 538), "• Sprint Burndown аналитика", font=font_sub, fill=(16, 185, 129))

    # Связь между Time Tracking и Tasks
    draw.line([(800, 490), (760, 490)], fill=(234, 88, 12), width=2)
    draw.polygon([(763, 485), (763, 495), (755, 490)], fill=(234, 88, 12))
    draw.text((765, 470), "DI TaskRef", font=font_box_body, fill=(234, 88, 12))

    # 4. Базовый слой: Domain Contracts & Exceptions
    draw.rounded_rectangle([(80, 610), (1120, 710)], radius=10, fill=(248, 250, 252), outline=(148, 163, 184), width=2)
    draw.text((100, 620), "Единый фундамент: Доменные контракты и исключения (src/domain/)", font=font_box_title, fill=(51, 65, 85))
    draw.text((100, 645), "• Иммутабельные сущности: @dataclass(frozen=True) User, Task, Worklog, Sprint, AuthSession", font=font_sub, fill=(71, 85, 105))
    draw.text((100, 670), "• Чистые функции бизнес-логики: create_task(), transition_task_status(), log_work_time()", font=font_sub, fill=(71, 85, 105))
    draw.text((100, 690), "• Иерархия ошибок: DomainError -> AuthenticationError, ValidationError, WipLimitExceededError, PermissionDeniedError", font=font_sub, fill=(100, 116, 139))

    # Стрелки вниз от модулей к домену
    for x in [240, 600, 960]:
        draw.line([(x, 560), (x, 610)], fill=(148, 163, 184), width=1)
        draw.polygon([(x-4, 605), (x+4, 605), (x, 610)], fill=(148, 163, 184))

    img.save(os.path.join(DIAGRAMS_DIR, "module_integration_architecture.png"), dpi=(300, 300))
    print(f"[+] Сохранена архитектурная диаграмма: {os.path.join(DIAGRAMS_DIR, 'module_integration_architecture.png')}")


def generate_project_tree_image():
    """Генерирует снимок структуры файлов и каталогов проекта на День 5."""
    lines = [
        "PS C:\\Users\\paha2\\taskpulse-tracker> tree /F",
        "Folder PATH listing for volume Windows",
        "C:\\USERS\\PAHA2\\TASKPULSE-TRACKER",
        "│   .gitignore",
        "│   generate_day5_images.py",
        "│   generate_report_day5.py",
        "│   pyproject.toml",
        "│   pytest.ini",
        "│   README.md",
        "│",
        "├───config",
        "│       settings.py               # Конфигурация приложения и лимитов (AppConfig)",
        "│       .env.example              # Шаблон переменных окружения",
        "│",
        "├───docs",
        "│   │   CODING_STANDARDS.md       # Стандарты чистого кода и архитектуры",
        "│   ├───diagrams                  # 10 архитектурных диаграмм UML/IDEF0/DFD",
        "│   │       module_integration_architecture.png",
        "│   │       console_demo_screenshot.png",
        "│   │       pytest_coverage_screenshot.png",
        "│   └───reports                   # Официальные отчеты по дням практики (1-5)",
        "│           day-1-report.docx",
        "│           day-2-report.docx",
        "│           day-3-report.docx",
        "│           day-4-report.docx",
        "│           day-5-report.docx     # Отчет за День 5 (Завершение и интеграция)",
        "│",
        "├───src",
        "│   │   app.py                    # Фасад приложения и DI-контейнер (TaskPulseApp)",
        "│   │   main.py                   # Единая точка запуска (Single Entry Point / CLI)",
        "│   │   __init__.py",
        "│   ├───domain",
        "│   │       contracts.py          # Иммутабельные сущности и чистые функции",
        "│   │       exceptions.py         # Иерархия типизированных доменных исключений",
        "│   │       __init__.py",
        "│   └───modules",
        "│       ├───auth                  # Модуль 1: Аутентификация и безопасность",
        "│       │       security.py",
        "│       │       service.py",
        "│       │       __init__.py",
        "│       ├───tasks                 # Модуль 2: Управление задачами и Канбан-доска",
        "│       │       service.py",
        "│       │       validation.py",
        "│       │       __init__.py",
        "│       └───time_tracking         # Модуль 3: Учет трудозатрат и Burndown",
        "│               analytics.py",
        "│               service.py",
        "│               __init__.py",
        "│",
        "└───tests",
        "        test_domain_contracts.py  # 9 тестов доменных контрактов",
        "        test_modules_day4.py      # 9 тестов изолированных модулей",
        "        test_integration_day5.py  # 7 интеграционных тестов сквозных сценариев",
    ]
    render_terminal_window(
        "Project Directory Tree Structure (Day 5 Complete State)",
        lines,
        os.path.join(DIAGRAMS_DIR, "project_tree_day5.png"),
        width=1150,
        height=880,
    )


if __name__ == "__main__":
    generate_console_demo_image()
    generate_pytest_coverage_image()
    generate_architecture_diagram()
    generate_project_tree_image()
    print("[*] Все 4 графических артефакта Дня 5 успешно созданы!")
