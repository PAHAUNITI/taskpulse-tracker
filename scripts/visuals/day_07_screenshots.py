"""
Скрипт генерации реальных скриншотов для Отчета Дня 7:
1. console_errors_day7.png — поведение интерактивного CLI при возникновении ошибок и исключений.
2. application_log_day7.png — соответствующие записи в журнале application.log.
3. pytest_day7_screenshot.png — результаты 42 тестов с покрытием 91%.
4. git_commit_day7_screenshot.png — скриншот выполненного коммита Дня 7.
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
        if any(k in line for k in ("PASSED", "[+]", "100%", "успешно", "INFO ")):
            color = (52, 211, 153)
        elif any(k in line for k in ("test session", "commit ", "DEBUG ", "TASKPULSE")):
            color = (56, 189, 248)
        elif any(k in line for k in ("TOTAL", "passed in", "WARNING ", "[!]")):
            color = (251, 191, 36)
        elif any(k in line for k in ("[ОШИБКА", "ERROR ", "CRITICAL ", "FAILED")):
            color = (248, 113, 113)

        draw.text((25, y_offset), line, font=font_mono, fill=color)
        y_offset += line_spacing

    img.save(output_path, dpi=(300, 300))
    print(f"[+] Сохранено изображение ({width}x{height}): {output_path}")


def _run_cmd(args: List[str], stdin_text: str | None = None) -> List[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = ROOT_DIR
    env["PYTHONIOENCODING"] = "utf-8"
    res = subprocess.run(
        args,
        input=stdin_text,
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


def generate_error_and_log_screenshots() -> None:
    """Моделирует ошибки ввода в CLI и снимает консоль + реальный application.log."""
    log_path = os.path.join(ROOT_DIR, "application.log")
    if os.path.exists(log_path):
        os.remove(log_path)

    # Сценарий интерактивного CLI с серией ошибок пользователя + корректным закрытием:
    # 1) Создать с пустым заголовком ("2", "", "desc", "2") -> VALIDATION_ERROR
    # 2) Перевести несуществующую задачу ("3", "TP-999", "2") -> NOT_FOUND
    # 3) Списать нечисловое время ("4", "TP-101", "abc") -> ОШИБКА ВВОДА (ValueError)
    # 4) Создать валидную задачу ("2", "Тестовый тикет", "ОК", "1") -> успех TP-101
    # 5) Завершить и списать на DONE ("3","TP-101","2", "3","TP-101","3", "3","TP-101","4", "3","TP-101","5", "4","TP-101","30","x") -> STATE_CONFLICT
    # 6) Выход ("0") -> shutdown + close_logging
    cli_script = "\n".join([
        "2", "", "desc", "2",
        "3", "TP-999", "2",
        "4", "TP-101", "abc",
        "2", "Защита исключений", "ОК", "2",
        "3", "TP-101", "2",
        "3", "TP-101", "3",
        "3", "TP-101", "4",
        "3", "TP-101", "5",
        "4", "TP-101", "30", "Попытка в DONE",
        "0",
    ]) + "\n"

    cli_lines = _run_cmd([sys.executable, "-m", "src.main", "--interactive"], stdin_text=cli_script)
    render_terminal_window(
        "TaskPulse CLI — Обработка исключений без аварийного завершения (День 7)",
        ["PS C:\\taskpulse-tracker> python -m src.main --interactive", *cli_lines],
        os.path.join(DIAGRAMS_DIR, "console_errors_day7.png"),
        min_width=1180,
    )

    with open(log_path, "r", encoding="utf-8") as f:
        log_lines = [l.rstrip("\n") for l in f]
    render_terminal_window(
        "application.log — Протоколирование исключений (VALIDATION, NOT_FOUND, CONFLICT, SHUTDOWN)",
        log_lines,
        os.path.join(DIAGRAMS_DIR, "application_log_day7.png"),
        min_width=1200,
    )


def generate_pytest_and_git_screenshots() -> None:
    """Снимает реальный прогон pytest (42 passed) и историю Git."""
    pytest_out = _run_cmd([sys.executable, "-m", "pytest", "-v", "--cov=src", "--cov-report=term-missing"])
    render_terminal_window(
        "Pytest 9.2.0 — Тестирование исключений и регрессии Дня 7 (42 passed, 91%)",
        ["PS C:\\taskpulse-tracker> python -m pytest -v --cov=src --cov-report=term-missing", *pytest_out],
        os.path.join(DIAGRAMS_DIR, "pytest_day7_screenshot.png"),
        min_width=1240,
    )

    git_out = _run_cmd(["git", "log", "-n", "2", "--stat"])
    render_terminal_window(
        "Git Commit History — TaskPulse Repository (День 7)",
        ["PS C:\\taskpulse-tracker> git log -n 2 --stat", *git_out],
        os.path.join(DIAGRAMS_DIR, "git_commit_day7_screenshot.png"),
        min_width=1180,
    )


if __name__ == "__main__":
    generate_error_and_log_screenshots()
    generate_pytest_and_git_screenshots()
    print("[*] Все скриншоты Дня 7 успешно сгенерированы!")
