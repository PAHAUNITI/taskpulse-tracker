"""
Скрипт генерации графических артефактов для Отчета Дня 6:
1. Снимки реальной отладочной сессии pdb (4 точки останова, стек вызовов, переменные, пошагово).
2. Скриншоты исходного кода ДО и ПОСЛЕ исправлений (BUG-001, BUG-002, BUG-003, BUG-004).
3. Снимок реального файла журнала application.log со всеми уровнями (DEBUG..CRITICAL).
4. Снимок повторного прогона pytest и покрытия (33 passed, 90% coverage).
5. Снимок истории коммитов Git (git log -n 2 --stat).
"""

import json
import os
import subprocess
import sys
from typing import List
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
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


def render_terminal_window(
    title: str,
    lines: List[str],
    output_path: str,
    min_width: int = 1180,
    highlight_pdb: bool = False,
) -> None:
    """Отрисовывает окно терминала Dark Mode с динамической высотой без обрезки."""
    font_mono = get_font("mono", 14)
    font_title = get_font("bold", 13)

    clean_lines = [line.replace("\r", "").replace("✓", "[PASS]") for line in lines]
    while clean_lines and not clean_lines[-1].strip():
        clean_lines.pop()

    max_len = max((len(ln) for ln in clean_lines), default=80)
    width = max(min_width, int(max_len * 8.2) + 60)
    line_spacing = 21
    height = 65 + len(clean_lines) * line_spacing + 25

    img = Image.new("RGB", (width, height), (15, 23, 42))
    draw = ImageDraw.Draw(img)

    draw.rectangle([(0, 0), (width, 40)], fill=(30, 41, 59))
    draw.line([(0, 40), (width, 40)], fill=(51, 65, 85), width=1)
    draw.ellipse([(15, 14), (27, 26)], fill=(239, 68, 68))
    draw.ellipse([(35, 14), (47, 26)], fill=(245, 158, 11))
    draw.ellipse([(55, 14), (67, 26)], fill=(16, 185, 129))
    draw.text((80, 12), title, font=font_title, fill=(203, 213, 225))

    y_offset = 54
    for line in clean_lines:
        color = (226, 232, 240)
        if highlight_pdb:
            if line.startswith("(Pdb)") or line.startswith("> ") or line.startswith("-> "):
                color = (56, 189, 248)
            elif "Breakpoint" in line or "breakpoint" in line:
                color = (251, 191, 36)
            elif "METRICS_BEFORE_FIX" in line or "'ghost_user_999'" in line or "100.0" in line:
                color = (248, 113, 113)
            elif line.startswith("--Call--") or line.startswith("--Return--"):
                color = (167, 139, 250)
        else:
            if any(k in line for k in ("PASSED", "[PASS]", "100%", "успешно", "INFO ")):
                color = (52, 211, 153)
            elif any(k in line for k in ("test session", "commit ", "DEBUG ")):
                color = (56, 189, 248)
            elif any(k in line for k in ("TOTAL", "passed in", "WARNING ")):
                color = (251, 191, 36)
            elif any(k in line for k in ("ERROR ", "CRITICAL ", "FAILED", "REDACTED")):
                color = (248, 113, 113)

        draw.text((25, y_offset), line, font=font_mono, fill=color)
        y_offset += line_spacing

    img.save(output_path, dpi=(300, 300))
    print(f"[+] Сохранено изображение ({width}x{height}): {output_path}")


def render_before_after_code(
    title: str,
    before_caption: str,
    before_lines: List[str],
    after_caption: str,
    after_lines: List[str],
    output_path: str,
) -> None:
    """Отрисовывает парный снимок кода ДО исправления и ПОСЛЕ исправления."""
    font_header = get_font("bold", 15)
    font_sub = get_font("bold", 13)
    font_mono = get_font("mono", 13)

    max_len = max(
        [len(l) for l in before_lines] + [len(l) for l in after_lines] + [len(before_caption), len(after_caption)]
    )
    width = max(1160, int(max_len * 7.8) + 80)
    line_h = 19
    before_h = 36 + len(before_lines) * line_h + 16
    after_h = 36 + len(after_lines) * line_h + 16
    height = 65 + before_h + 20 + after_h + 25

    img = Image.new("RGB", (width, height), (248, 250, 252))
    draw = ImageDraw.Draw(img)

    # Верхний заголовок
    draw.rectangle([(0, 0), (width, 46)], fill=(15, 23, 42))
    draw.text((24, 14), title, font=font_header, fill=(248, 250, 252))

    # Блок ДО
    y = 62
    draw.rounded_rectangle([(20, y), (width - 20, y + before_h)], radius=8, fill=(25, 17, 24), outline=(220, 38, 38), width=2)
    draw.rectangle([(22, y + 2), (width - 22, y + 32)], fill=(127, 29, 29))
    draw.text((34, y + 8), f"ДО ИСПРАВЛЕНИЯ — {before_caption}", font=font_sub, fill=(254, 226, 226))

    cy = y + 40
    for ln in before_lines:
        col = (254, 202, 202) if ln.lstrip().startswith("-") else (226, 232, 240)
        draw.text((32, cy), ln, font=font_mono, fill=col)
        cy += line_h

    # Блок ПОСЛЕ
    y2 = y + before_h + 20
    draw.rounded_rectangle([(20, y2), (width - 20, y2 + after_h)], radius=8, fill=(15, 23, 42), outline=(16, 185, 129), width=2)
    draw.rectangle([(22, y2 + 2), (width - 22, y2 + 32)], fill=(6, 78, 59))
    draw.text((34, y2 + 8), f"ПОСЛЕ ИСПРАВЛЕНИЯ — {after_caption}", font=font_sub, fill=(209, 250, 229))

    cy = y2 + 40
    for ln in after_lines:
        col = (110, 231, 183) if ln.lstrip().startswith("+") else (226, 232, 240)
        draw.text((32, cy), ln, font=font_mono, fill=col)
        cy += line_h

    img.save(output_path, dpi=(300, 300))
    print(f"[+] Сохранено сравнение кода ({width}x{height}): {output_path}")


def _run_cmd(args: List[str]) -> List[str]:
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
    out = res.stdout.strip().splitlines()
    if res.stderr.strip() and res.returncode != 0:
        out.extend(res.stderr.strip().splitlines())
    return out


def generate_pdb_screenshots() -> None:
    """Генерирует 2 чётких скриншота из сохранённой реальной pdb-сессии с 4 точками останова."""
    pdb_file = r"C:\Users\paha2\.gemini\antigravity\brain\7e29f4f9-9c77-4feb-884d-9f92407d0245\scratch\pdb_session_before.txt"
    if not os.path.exists(pdb_file):
        print("[!] pdb_session_before.txt не найден")
        return

    with open(pdb_file, "r", encoding="utf-8") as f:
        all_lines = [l.rstrip("\n") for l in f]

    # Укорачиваем длинный абсолютный префикс для чистоты чтения в окне терминала
    short_lines = [
        l.replace(r"c:\users\paha2\.gemini\antigravity\scratch\taskpulse-tracker\\", "")
        .replace(r"c:\users\paha2\.gemini\antigravity\brain\7e29f4f9-9c77-4feb-884d-9f92407d0245\scratch\\", "debug\\")
        .replace(r"c:\users\paha2\appdata\local\programs\python\python312\lib\\", "python312\\")
        for l in all_lines
    ]

    split_idx = next((i for i, l in enumerate(short_lines) if "src\\app.py(139)" in l and l.startswith(">")), len(short_lines) // 2)
    part1 = ["PS C:\\taskpulse-tracker> python -m pdb debug\\repro_bugs_target.py", *short_lines[:split_idx]]
    part2 = ["... (продолжение отладочной сессии pdb: Breakpoints 3 и 4) ...", *short_lines[split_idx:]]

    render_terminal_window(
        "Python Debugger (pdb) — Breakpoints 1–2: Auth Normalization & Tiny Estimate",
        part1,
        os.path.join(DIAGRAMS_DIR, "pdb_debug_part1_day6.png"),
        min_width=1180,
        highlight_pdb=True,
    )
    render_terminal_window(
        "Python Debugger (pdb) — Breakpoints 3–4: Call Stack (w), Step Into (s), Variables (p)",
        part2,
        os.path.join(DIAGRAMS_DIR, "pdb_debug_part2_day6.png"),
        min_width=1180,
        highlight_pdb=True,
    )


def generate_before_after_screenshots() -> None:
    """Генерирует скриншоты кода ДО и ПОСЛЕ для BUG-001, BUG-002, BUG-003 и BUG-004."""
    # BUG-001: auth/service.py
    before_bug1 = [
        " 63:         \"\"\"Регистрирует нового пользователя с хэшированием пароля.\"\"\"",
        "-64:         if not username or len(username.strip()) < 3:",
        "-65:             raise ValidationError(\"Имя пользователя должно содержать не менее 3 символов.\")",
        "-67:         if not validate_email_format(email):",
        "-70:         if username in self._users:  # пробелы не удалялись, дубль email не проверялся!",
        "-80:             username=username,",
        "-81:             email=email,",
        "-87:         self._users[username] = creds",
        " 90:     def authenticate(self, username: str, password: str, ...):",
        "-92:         creds = self._users.get(username)  # пробелы по краям ломали вход",
    ]
    after_bug1 = [
        "+58:     def _validate_registration(self, clean_username: str, clean_email: str) -> None:",
        "+71:         if any(creds.email == clean_email for creds in self._users.values()):",
        "+73:             raise ValidationError(f\"Пользователь с email '{clean_email}' уже существует.\")",
        " 84:     def register_user(self, ...):",
        "+86:         clean_username = username.strip() if isinstance(username, str) else \"\"",
        "+87:         clean_email = email.strip().lower() if isinstance(email, str) else \"\"",
        "+88:         self._validate_registration(clean_username, clean_email)",
        "+106:        self._users[clean_username] = creds",
        "+107:        logger.info(\"User registered: id=%s username=%s role=%s\", user_id, clean_username, role.value)",
        "+112:        clean_username = username.strip() if isinstance(username, str) else \"\"",
    ]
    render_before_after_code(
        "BUG-001: Нормализация логина/email и запрет дубликатов (src/modules/auth/service.py)",
        "src/modules/auth/service.py (День 5)",
        before_bug1,
        "src/modules/auth/service.py (День 6 — исправлено + добавлено логирование)",
        after_bug1,
        os.path.join(DIAGRAMS_DIR, "code_diff_bug001_day6.png"),
    )

    # BUG-002: tasks/validation.py
    before_bug2 = [
        "  8: def validate_task_input(title: str, estimated_hours: float) -> None:",
        "-10:     if not title or len(title.strip()) < 3:",
        " 11:         raise ValidationError(\"Название задачи должно содержать минимум 3 символа.\")",
        "-16:     if estimated_hours <= 0:  # float('nan'), True и 0.001 ч (0 мин!) проходили!",
        " 17:         raise ValidationError(\"Оценка трудоемкости задачи должна быть строго больше нуля.\")",
        " 19:     if estimated_hours > 1000:",
        " 20:         raise ValidationError(\"Слишком большая оценка трудоемкости (максимум 1000 часов).\")",
    ]
    after_bug2 = [
        "+ 5: import math",
        "  9: def validate_task_input(title: str, estimated_hours: float) -> None:",
        "+11:     if not isinstance(title, str) or len(title.strip()) < 3:",
        " 12:         raise ValidationError(\"Название задачи должно содержать минимум 3 символа.\")",
        "+17:     if isinstance(estimated_hours, bool) or not isinstance(estimated_hours, (int, float)) or not math.isfinite(estimated_hours):",
        "+22:         raise ValidationError(\"Оценка трудоемкости должна быть конечным числом.\")",
        "+27:     if round(estimated_hours * 60) < 1:",
        "+28:         raise ValidationError(\"Минимальная оценка трудоемкости составляет 1 минуту.\")",
    ]
    render_before_after_code(
        "BUG-002: Защита валидатора задач от NaN/Inf, bool и нулевых минут (src/modules/tasks/validation.py)",
        "src/modules/tasks/validation.py (День 5)",
        before_bug2,
        "src/modules/tasks/validation.py (День 6 — исправлено)",
        after_bug2,
        os.path.join(DIAGRAMS_DIR, "code_diff_bug002_day6.png"),
    )

    # BUG-003 & BUG-004: analytics.py и app.py
    before_bug34 = [
        "--- analytics.py ---",
        " 47:     completed_count = sum(1 for t in tasks if t.status == TaskStatus.DONE)",
        "-51:     if planned_hours > 0:  # capacity_hours < 0 не проверялся!",
        "-52:         completion_rate = round(min(100.0, (spent_hours / planned_hours) * 100.0), 1)",
        "--- app.py ---",
        " 136:    def assign_ticket(self, task_id: str, assignee_id: Optional[str]) -> Task:",
        " 138:        user = self._require_auth()",
        "-139:        return self.task_service.assign_task(task_id, assignee_id, user.role)  # призрак проходил!",
    ]
    after_bug34 = [
        "--- analytics.py ---",
        "+45:     if isinstance(capacity_hours, bool) or not math.isfinite(capacity_hours) or capacity_hours < 0:",
        "+50:         raise ValidationError(\"Емкость команды в спринте должна быть неотрицательным числом.\")",
        "+56:     completed_estimated_min = sum(t.estimated_minutes for t in tasks if t.status == TaskStatus.DONE)",
        "+69:     completion_rate = round((completed_estimated_min / total_estimated_min) * 100.0, 1)",
        "+70:     effort_rate = round(min(100.0, (total_spent_min / total_estimated_min) * 100.0), 1)",
        "--- app.py ---",
        "+163:    if assignee_id is not None:",
        "+165:        self.auth_service.get_user(assignee_id)  # интеграционная проверка с AuthService",
        " 170:    return self.task_service.assign_task(task_id, assignee_id, user.role)",
    ]
    render_before_after_code(
        "BUG-003 & BUG-004: Корректная формула Burndown и интеграционная проверка исполнителя",
        "analytics.py + app.py (День 5)",
        before_bug34,
        "analytics.py + app.py (День 6 — исправлено)",
        after_bug34,
        os.path.join(DIAGRAMS_DIR, "code_diff_bug003_004_day6.png"),
    )


def generate_application_log_screenshot() -> None:
    """Генерирует реальный application.log (включая демо и CLI ошибку) и снимает его скриншот."""
    log_path = os.path.join(ROOT_DIR, "application.log")
    if os.path.exists(log_path):
        os.remove(log_path)

    # 1. Запускаем штатное демо (пишет DEBUG, INFO, WARNING при WIP)
    _run_cmd([sys.executable, "-m", "src.main"])

    # 2. Запускаем интерактивный CLI с ошибкой (пишет WARNING, ERROR при неверном действии и INFO shutdown)
    env = os.environ.copy()
    env["PYTHONPATH"] = ROOT_DIR
    env["PYTHONIOENCODING"] = "utf-8"
    subprocess.run(
        [sys.executable, "-m", "src.main", "--interactive"],
        input="99\n2\nТест\n\n0\n0\n",
        cwd=ROOT_DIR,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    with open(log_path, "r", encoding="utf-8") as f:
        log_lines = [l.rstrip("\n") for l in f]

    render_terminal_window(
        "application.log — Журнал событий системы TaskPulse (DEBUG / INFO / WARNING / ERROR)",
        log_lines,
        os.path.join(DIAGRAMS_DIR, "application_log_day6.png"),
        min_width=1180,
    )


def generate_pytest_and_git_screenshots() -> None:
    """Снимает реальный вывод pytest (33 passed, 90%) и git log."""
    pytest_out = _run_cmd(
        [sys.executable, "-m", "pytest", "-v", "--cov=src", "--cov-report=term-missing"]
    )
    render_terminal_window(
        "Pytest 9.2.0 — Повторное и регрессионное тестирование Дня 6 (33 passed, 90%)",
        ["PS C:\\taskpulse-tracker> python -m pytest -v --cov=src --cov-report=term-missing", *pytest_out],
        os.path.join(DIAGRAMS_DIR, "pytest_day6_screenshot.png"),
        min_width=1220,
    )

    git_out = _run_cmd(["git", "log", "-n", "2", "--stat"])
    render_terminal_window(
        "Git Commit History — TaskPulse Repository (День 6)",
        ["PS C:\\taskpulse-tracker> git log -n 2 --stat", *git_out],
        os.path.join(DIAGRAMS_DIR, "git_commit_day6_screenshot.png"),
        min_width=1180,
    )


if __name__ == "__main__":
    generate_pdb_screenshots()
    generate_before_after_screenshots()
    generate_application_log_screenshot()
    generate_pytest_and_git_screenshots()
    print("[*] Все графические артефакты Дня 6 сгенерированы!")
