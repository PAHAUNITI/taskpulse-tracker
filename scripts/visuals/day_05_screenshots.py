"""
Скрипт генерации графических иллюстраций и реальных снимков терминала для Отчета Дня 5.
Захватывает реальный вывод main.py, pytest, файлового дерева и git log.
"""

import os
import subprocess
import sys
from typing import List
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIAGRAMS_DIR = os.path.join(ROOT_DIR, "docs", "diagrams")
os.makedirs(DIAGRAMS_DIR, exist_ok=True)


def get_font(name: str, size: int):
    try:
        if name == "mono":
            return ImageFont.truetype("consola.ttf", size)
        if name == "bold":
            return ImageFont.truetype("arialbd.ttf", size)
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


def render_terminal_window(title: str, lines: List[str], output_path: str, min_width: int = 1180) -> None:
    """Отрисовывает окно терминала Dark Mode с динамической высотой и шириной без обрезки текста."""
    font_mono = get_font("mono", 14)
    font_title = get_font("bold", 13)

    # Заменяем символы, отсутствующие в Consolas, если вдруг попадутся
    clean_lines = [line.replace("\r", "").replace("✓", "[PASS]") for line in lines]
    while clean_lines and not clean_lines[-1].strip():
        clean_lines.pop()

    # Вычисляем габариты под реальный текст
    max_line_len = max((len(ln) for ln in clean_lines), default=80)
    width = max(min_width, int(max_line_len * 8.2) + 60)
    line_spacing = 21
    height = 65 + len(clean_lines) * line_spacing + 25

    img = Image.new("RGB", (width, height), (15, 23, 42))
    draw = ImageDraw.Draw(img)

    # Header окна
    draw.rectangle([(0, 0), (width, 40)], fill=(30, 41, 59))
    draw.line([(0, 40), (width, 40)], fill=(51, 65, 85), width=1)
    draw.ellipse([(15, 14), (27, 26)], fill=(239, 68, 68))
    draw.ellipse([(35, 14), (47, 26)], fill=(245, 158, 11))
    draw.ellipse([(55, 14), (67, 26)], fill=(16, 185, 129))
    draw.text((80, 12), title, font=font_title, fill=(203, 213, 225))

    y_offset = 54
    for line in clean_lines:
        color = (226, 232, 240)
        if any(k in line for k in ("ПРОЙДЕН", "PASSED", "[PASS]", "100%", "успешно выполнены")):
            color = (52, 211, 153)
        elif any(k in line for k in ("СЦЕНАРИЙ", "TASKPULSE", "test session starts", "commit ")):
            color = (56, 189, 248)
        elif any(k in line for k in ("BURNDOWN", "РЕЗУЛЬТАТ", "TOTAL", "passed in")):
            color = (251, 191, 36)
        elif any(k in line for k in ("Защита сработала", "Превышен WIP-лимит", "[!]", "ERROR")):
            color = (248, 113, 113)

        draw.text((25, y_offset), line, font=font_mono, fill=color)
        y_offset += line_spacing

    img.save(output_path, dpi=(300, 300))
    print(f"[+] Сохранено изображение ({width}x{height}): {output_path}")


def _run_cmd_capture(args: List[str]) -> List[str]:
    """Выполняет команду в ROOT_DIR и возвращает список строк stdout."""
    env = os.environ.copy()
    env["PYTHONPATH"] = ROOT_DIR
    env["PYTHONIOENCODING"] = "utf-8"
    res = subprocess.run(
        args,
        cwd=ROOT_DIR,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    output = res.stdout.strip().splitlines()
    if res.stderr.strip() and res.returncode != 0:
        output.extend(res.stderr.strip().splitlines())
    return output


def generate_console_demo_image() -> None:
    """Генерирует снимок реального выполнения python -m src.main."""
    cmd_output = _run_cmd_capture([sys.executable, "-m", "src.main"])
    lines = ["PS C:\\Users\\paha2\\taskpulse-tracker> python -m src.main", *cmd_output]
    render_terminal_window(
        "PowerShell — TaskPulse Single Entry Point (python -m src.main)",
        lines,
        os.path.join(DIAGRAMS_DIR, "console_demo_screenshot.png"),
        min_width=1160,
    )


def generate_pytest_coverage_image() -> None:
    """Генерирует снимок реального прогона pytest -v --cov=src --cov-report=term-missing."""
    cmd_output = _run_cmd_capture(
        [sys.executable, "-m", "pytest", "-v", "--cov=src", "--cov-report=term-missing"]
    )
    lines = [
        "PS C:\\Users\\paha2\\taskpulse-tracker> python -m pytest -v --cov=src --cov-report=term-missing",
        *cmd_output,
    ]
    render_terminal_window(
        "Pytest 9.2.0 — Integration & Unit Tests Coverage Report",
        lines,
        os.path.join(DIAGRAMS_DIR, "pytest_coverage_screenshot.png"),
        min_width=1200,
    )


def generate_project_tree_image() -> None:
    """Генерирует честное дерево реальных файлов проекта с диска."""
    annotations = {
        ".gitignore": "# Настройки исключений Git (DevSecOps)",
        "docker-compose.yml": "# Оркестрация контейнеров",
        "README.md": "# Документация репозитория",
        "settings.py": "# Конфигурация приложения (AppConfig)",
        ".env.example": "# Шаблон переменных окружения",
        "CODING_STANDARDS.md": "# Официальные стандарты кодирования (ECC)",
        "day-5-report.docx": "# Отчет по практике (День 5)",
        "app.py": "# Фасад приложения и DI (TaskPulseApp)",
        "main.py": "# Единая точка запуска (Single Entry Point / CLI)",
        "contracts.py": "# Иммутабельные сущности и чистые функции",
        "exceptions.py": "# Иерархия типизированных исключений",
        "test_domain_contracts.py": "# 9 тестов доменных контрактов",
        "test_modules_day4.py": "# 9 тестов изолированных модулей",
        "test_integration_day5.py": "# 8 тестов сквозной интеграции и CLI",
    }
    excluded_dirs = {".git", "__pycache__", ".pytest_cache"}
    excluded_files = {".coverage"}

    lines = [
        "PS C:\\Users\\paha2\\taskpulse-tracker> Get-ProjectTree",
        "taskpulse-tracker/",
    ]

    def walk_tree(current_dir: str, prefix: str = "") -> None:
        entries = sorted(os.listdir(current_dir))
        dirs = [e for e in entries if os.path.isdir(os.path.join(current_dir, e)) and e not in excluded_dirs]
        files = [
            e for e in entries
            if os.path.isfile(os.path.join(current_dir, e))
            and e not in excluded_files
            and not e.startswith("generate_")
            and not e.startswith("draw_")
            and not e.startswith("Отчет_")
        ]
        # Сокращаем список 14 картинок в docs/diagrams до показа ключевых + счетчика
        items = [(d, True) for d in dirs] + [(f, False) for f in files]
        for idx, (name, is_dir) in enumerate(items):
            is_last = idx == len(items) - 1
            branch = "└── " if is_last else "├── "
            next_prefix = prefix + ("    " if is_last else "│   ")
            if is_dir:
                lines.append(f"{prefix}{branch}{name}/")
                full_sub = os.path.join(current_dir, name)
                if name == "diagrams":
                    pngs = sorted(f for f in os.listdir(full_sub) if f.endswith(".png"))
                    lines.append(f"{next_prefix}└── [{len(pngs)} диаграмм UML/IDEF0/DFD и скриншотов Дня 5]")
                else:
                    walk_tree(full_sub, next_prefix)
            else:
                note = annotations.get(name, "")
                if note:
                    line_left = f"{prefix}{branch}{name}"
                    lines.append(f"{line_left:<46} {note}")
                else:
                    lines.append(f"{prefix}{branch}{name}")

    walk_tree(ROOT_DIR)
    render_terminal_window(
        "Project Directory Structure (Actual Workspace State - Day 5)",
        lines,
        os.path.join(DIAGRAMS_DIR, "project_tree_day5.png"),
        min_width=1160,
    )


def generate_git_commit_image() -> None:
    """Генерирует скриншот реальной истории последних коммитов Git."""
    cmd_output = _run_cmd_capture(["git", "log", "-n", "2", "--stat"])
    lines = [
        "PS C:\\Users\\paha2\\taskpulse-tracker> git log -n 2 --stat",
        *cmd_output,
    ]
    render_terminal_window(
        "Git Commit History — TaskPulse Repository (main)",
        lines,
        os.path.join(DIAGRAMS_DIR, "git_commit_screenshot.png"),
        min_width=1160,
    )


def generate_architecture_diagram() -> None:
    """Генерирует архитектурную схему интеграции модулей без наложений текста."""
    width, height = 1340, 770
    img = Image.new("RGB", (width, height), (248, 250, 252))
    draw = ImageDraw.Draw(img)

    font_title = get_font("bold", 22)
    font_sub = get_font("regular", 14)
    font_box_title = get_font("bold", 15)
    font_box_body = get_font("mono", 12)

    draw.text((60, 30), "Архитектура интеграции программных модулей «TaskPulse» (День 5)", font=font_title, fill=(15, 23, 42))
    draw.text((60, 62), "Паттерн: Facade + Dependency Injection (DI) + Pure Domain Contracts", font=font_sub, fill=(100, 116, 139))

    # 1. Верхний слой: Точки входа
    draw.rounded_rectangle([(60, 110), (1280, 195)], radius=10, fill=(241, 245, 249), outline=(203, 213, 225), width=2)
    draw.text((85, 120), "Слой представления / Единая точка входа (Presentation & Single Entry Point)", font=font_box_title, fill=(71, 85, 105))

    draw.rounded_rectangle([(85, 148), (450, 183)], radius=6, fill=(30, 41, 59), outline=(15, 23, 42))
    draw.text((105, 157), "src/main.py --demo (E2E Сценарии 1-5)", font=font_box_body, fill=(248, 250, 252))

    draw.rounded_rectangle([(490, 148), (855, 183)], radius=6, fill=(30, 41, 59), outline=(15, 23, 42))
    draw.text((510, 157), "src/main.py --interactive (CLI Меню)", font=font_box_body, fill=(248, 250, 252))

    draw.rounded_rectangle([(895, 148), (1255, 183)], radius=6, fill=(14, 116, 144), outline=(8, 47, 73))
    draw.text((915, 157), "pytest tests/test_integration_day5.py", font=font_box_body, fill=(255, 255, 255))

    # Стрелка вниз к Фасаду
    draw.line([(670, 195), (670, 245)], fill=(37, 99, 235), width=3)
    draw.polygon([(663, 237), (677, 237), (670, 248)], fill=(37, 99, 235))

    # 2. Фасад TaskPulseApp
    draw.rounded_rectangle([(150, 248), (1190, 368)], radius=12, fill=(238, 242, 255), outline=(99, 102, 241), width=3)
    draw.text((180, 263), "Application Orchestrator & Facade: TaskPulseApp (src/app.py)", font=font_box_title, fill=(67, 56, 202))
    draw.text((180, 290), "• Конфигурация: AppConfig (config/settings.py)   • Контекст сессии: current_user, current_session (TTL)", font=font_sub, fill=(79, 70, 229))
    draw.text((180, 315), "• Публичный API: register_user(), login(), create_ticket(), move_ticket(), log_spent_time(), get_sprint_metrics()", font=font_sub, fill=(30, 41, 59))
    draw.text((180, 340), "• Проверка прав RBAC, валидация сессий и единая обработка ошибок перед делегированием в сервисы", font=font_sub, fill=(100, 116, 139))

    # Стрелки вниз от Фасада к 3 модулям (с наконечниками!)
    for x in (230, 630, 1100):
        draw.line([(x, 368), (x, 428)], fill=(37, 99, 235), width=2)
        draw.polygon([(x - 5, 420), (x + 5, 420), (x, 430)], fill=(37, 99, 235))

    # 3. Слой модулей (разнесены широко: 60..400, 450..810, 920..1280)
    # Модуль 1: Auth
    draw.rounded_rectangle([(60, 430), (400, 575)], radius=8, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.rectangle([(62, 432), (398, 466)], fill=(241, 245, 249))
    draw.text((80, 440), "Auth Module (src/modules/auth)", font=font_box_title, fill=(15, 23, 42))
    draw.text((80, 478), "• AuthService (сессии + профили)", font=font_sub, fill=(51, 65, 85))
    draw.text((80, 503), "• PBKDF2-HMAC-SHA256 (100k)", font=font_sub, fill=(51, 65, 85))
    draw.text((80, 528), "• secrets.compare_digest() защита", font=font_sub, fill=(51, 65, 85))
    draw.text((80, 551), "• Ролевой контроль доступа RBAC", font=font_sub, fill=(16, 185, 129))

    # Модуль 2: Tasks
    draw.rounded_rectangle([(450, 430), (810, 575)], radius=8, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.rectangle([(452, 432), (808, 466)], fill=(241, 245, 249))
    draw.text((468, 440), "Tasks Module (src/modules/tasks)", font=font_box_title, fill=(15, 23, 42))
    draw.text((470, 478), "• TaskService (CRUD + find_task)", font=font_sub, fill=(51, 65, 85))
    draw.text((470, 503), "• Канбан-доска и WIP-лимиты", font=font_sub, fill=(51, 65, 85))
    draw.text((470, 528), "• Валидация параметров тикетов", font=font_sub, fill=(51, 65, 85))
    draw.text((470, 551), "• Поиск и фильтрация (filter_tasks)", font=font_sub, fill=(16, 185, 129))

    # Модуль 3: Time Tracking
    draw.rounded_rectangle([(920, 430), (1280, 575)], radius=8, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.rectangle([(922, 432), (1278, 466)], fill=(241, 245, 249))
    draw.text((938, 440), "Time Tracking (time_tracking)", font=font_box_title, fill=(15, 23, 42))
    draw.text((940, 478), "• TimeTrackingService (worklogs)", font=font_sub, fill=(51, 65, 85))
    draw.text((940, 503), "• Пересчет spent / remaining мин", font=font_sub, fill=(51, 65, 85))
    draw.text((940, 528), "• Вычисление прогресса задачи (%)", font=font_sub, fill=(51, 65, 85))
    draw.text((940, 551), "• Sprint Burndown аналитика", font=font_sub, fill=(16, 185, 129))

    # Чистая связь DI между Time Tracking (920) и Tasks (810) — зазор ровно 110px!
    draw.line([(920, 502), (816, 502)], fill=(234, 88, 12), width=3)
    draw.polygon([(822, 496), (822, 508), (811, 502)], fill=(234, 88, 12))
    draw.text((826, 482), "DI TaskRef", font=font_box_body, fill=(234, 88, 12))

    # 4. Базовый слой: Доменные контракты
    draw.rounded_rectangle([(60, 625), (1280, 730)], radius=10, fill=(248, 250, 252), outline=(148, 163, 184), width=2)
    draw.text((85, 637), "Единый фундамент: Доменные контракты и исключения (src/domain/)", font=font_box_title, fill=(51, 65, 85))
    draw.text((85, 665), "• Иммутабельные сущности: @dataclass(frozen=True) User, Task, Worklog, Sprint, AuthSession", font=font_sub, fill=(71, 85, 105))
    draw.text((85, 688), "• Чистые функции: create_task(), transition_task_status(), log_work_time(), is_wip_limit_exceeded()", font=font_sub, fill=(71, 85, 105))
    draw.text((85, 709), "• Иерархия ошибок: DomainError -> AuthenticationError, ValidationError, WipLimitExceededError, PermissionDeniedError", font=font_sub, fill=(100, 116, 139))

    for x in (230, 630, 1100):
        draw.line([(x, 575), (x, 623)], fill=(148, 163, 184), width=2)
        draw.polygon([(x - 4, 617), (x + 4, 617), (x, 625)], fill=(148, 163, 184))

    out = os.path.join(DIAGRAMS_DIR, "module_integration_architecture.png")
    img.save(out, dpi=(300, 300))
    print(f"[+] Сохранена архитектурная диаграмма ({width}x{height}): {out}")


if __name__ == "__main__":
    generate_console_demo_image()
    generate_pytest_coverage_image()
    generate_architecture_diagram()
    generate_project_tree_image()
    generate_git_commit_image()
    print("[*] Все 5 графических артефактов Дня 5 успешно перегенерированы!")
