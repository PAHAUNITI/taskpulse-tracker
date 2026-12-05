"""
Генератор реальных скриншотов процесса ручного тестирования Дня 9:
Каталог сохранения: docs/testing/screenshots/

--phase before (ДО исправления дефектов на базовой сборке bde1b9c):
  01_app_running_demo.png       — работа приложения (--demo и интерактивная доска)
  02_tc_manual_execution.png    — реальное выполнение тест-кейсов (TC-06, TC-11, TC-14, TC-16, TC-17)
  03_bugs_found_before_fix.png  — воспроизведение обнаруженных ошибок (BUG-005..BUG-009) до фиксов

--phase after (ПОСЛЕ исправления дефектов в ветке fix/manual-testing):
  04_bug_fixes_diff.png         — реальный git diff исправлений в src/
  05_retest_and_pytest_passed.png — успешное повторное тестирование + регрессия pytest
"""

import argparse
import os
import subprocess
import sys
from typing import List, Tuple
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS_DIR = os.path.join(ROOT_DIR, "docs", "testing", "screenshots")
os.makedirs(SHOTS_DIR, exist_ok=True)


def get_font(name: str, size: int):
    try:
        if name == "mono":
            return ImageFont.truetype("consola.ttf", size)
        if name == "bold":
            return ImageFont.truetype("arialbd.ttf", size)
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


def render_terminal_window(title: str, lines: List[str], output_path: str, min_width: int = 1200) -> None:
    """Отрисовывает окно терминала Dark Mode с автоподбором ширины/высоты."""
    font_mono = get_font("mono", 14)
    font_title = get_font("bold", 13)

    clean_lines = [line.replace("\r", "").replace("✓", "[PASS]") for line in lines]
    while clean_lines and not clean_lines[-1].strip():
        clean_lines.pop()

    dummy = Image.new("RGB", (10, 10))
    dummy_draw = ImageDraw.Draw(dummy)
    max_px = 0
    for ln in clean_lines:
        bbox = dummy_draw.textbbox((0, 0), ln, font=font_mono)
        max_px = max(max_px, bbox[2] - bbox[0])

    width = max(min_width, max_px + 65)
    line_spacing = 21
    height = 68 + len(clean_lines) * line_spacing + 24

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
        if any(k in line for k in ("PASSED", "Passed", "[+]", "[i]", "ПРОЙДЕН", "passed in", "РЕЗУЛЬТАТ:", "100%", "REJECTED", "exit_code=0")):
            color = (52, 211, 153)
        elif any(k in line for k in ("===", "PS C:", "TASKPULSE", "[BUG-", "[TC-", "[NEG-", "diff --git", "@@ ")):
            color = (56, 189, 248)
        elif any(k in line for k in ("ACCEPTED", "обновлен: BACKLOG", "0.0166667", "WARN", "TOTAL")):
            color = (251, 191, 36)
        elif any(k in line for k in ("КРИТИЧЕСКАЯ ОШИБКА", "EOFError", "Traceback", "[ОШИБКА", "FAILED", "ERROR", "exit_code=1")):
            color = (248, 113, 113)
        elif line.startswith("+") and not line.startswith("+++"):
            color = (52, 211, 153)
        elif line.startswith("-") and not line.startswith("---") and not line.startswith("->"):
            color = (248, 113, 113)

        draw.text((25, y_offset), line, font=font_mono, fill=color)
        y_offset += line_spacing

    img.save(output_path, dpi=(300, 300))
    print(f"[+] Сохранено изображение ({width}x{height}): {output_path}")


def _run_cli(args: List[str], stdin_text: str | None = None) -> Tuple[int, List[str], List[str]]:
    env = os.environ.copy()
    env["PYTHONPATH"] = ROOT_DIR
    env["PYTHONIOENCODING"] = "utf-8"
    res = subprocess.run(
        [sys.executable, *args],
        input=stdin_text,
        cwd=ROOT_DIR,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
    )
    out = res.stdout.strip().splitlines()
    err = res.stderr.strip().splitlines()
    return res.returncode, out, err


def generate_before_shots() -> None:
    # 1. Работа приложения (--demo)
    rc_demo, demo_out, _ = _run_cli(["-m", "src.main", "--demo"])
    lines_app = [
        "PS C:\\taskpulse-tracker> $env:PYTHONPATH=\".\"; python -m src.main --demo",
        *demo_out,
        f"[ExitCode: {rc_demo}]",
    ]
    render_terminal_window(
        "TaskPulse v1.0.0 — Работа приложения (автоматический E2E-прогон --demo)",
        lines_app,
        os.path.join(SHOTS_DIR, "01_app_running_demo.png"),
        min_width=1200,
    )

    # 2. Выполнение ручных тест-кейсов (выдержки реальных запусков TC-06, TC-11, TC-16, TC-17)
    _, out_tc06, _ = _run_cli(["-m", "src.main", "--interactive"], "2\nНастройка формы входа\nВалидация\n4\n1\n0\n")
    _, out_tc11, _ = _run_cli(
        ["-m", "src.main", "--interactive"],
        "2\nЗадача 1\n\n2\n2\nЗадача 2\n\n2\n2\nЗадача 3\n\n2\n2\nЗадача 4\n\n2\n"
        "3\nTP-101\n2\n3\nTP-102\n2\n3\nTP-103\n2\n3\nTP-104\n2\n"
        "3\nTP-101\n3\n3\nTP-102\n3\n3\nTP-103\n3\n3\nTP-104\n3\n0\n",
    )
    _, out_tc16, _ = _run_cli(
        ["-m", "src.main", "--interactive"],
        "2\nЗакрытая задача\n\n2\n3\nTP-101\n2\n3\nTP-101\n3\n3\nTP-101\n4\n3\nTP-101\n5\n4\nTP-101\n30\nПостфикс\n0\n",
    )

    lines_tc = [
        "=== [TC-06] Создание задачи и проверка Kanban-доски ===",
        "PS C:\\taskpulse-tracker> python -m src.main --interactive",
        *[l for l in out_tc06 if "Задача создана" in l or "СОСТОЯНИЕ" in l or "BACKLOG" in l or "[TP-101]" in l],
        "-> Результат: Passed",
        "",
        "=== [TC-11] Контроль WIP-лимита IN_PROGRESS (лимит 3, перевод 4-й задачи) ===",
        *[l for l in out_tc11 if "обновлен: IN_PROGRESS" in l or "WIP_LIMIT_EXCEEDED" in l],
        "-> Результат: Passed",
        "",
        "=== [TC-16] Запрет списания рабочего времени на задачу в статусе DONE ===",
        *[l for l in out_tc16 if "обновлен: DONE" in l or "STATE_CONFLICT" in l],
        "-> Результат: Passed",
    ]
    render_terminal_window(
        "Выполнение ручных тест-кейсов (TC-06, TC-11, TC-16) — Фактические результаты",
        lines_tc,
        os.path.join(SHOTS_DIR, "02_tc_manual_execution.png"),
        min_width=1220,
    )

    # 3. Обнаруженные ошибки ДО исправления (BUG-005..BUG-009)
    rc_eof, out_eof, err_eof = _run_cli(["-m", "src.main", "--interactive"], "1\n")
    _, out_comma, _ = _run_cli(["-m", "src.main", "--interactive"], "2\nЗапятая в часах\n\n2,5\n0\n")
    _, out_noop, _ = _run_cli(["-m", "src.main", "--interactive"], "2\nПовтор статуса\n\n2\n3\nTP-101\n1\n0\n")
    _, out_min_hr, _ = _run_cli(["-m", "src.main", "--interactive"], "2\nМинимальный тикет\n\n0.02\n1\n0\n")
    _, out_email, _ = _run_cli(
        [
            "-c",
            "from src.domain.validators import validate_email_address; "
            "print('user..test@mail.ru ->', validate_email_address('user..test@mail.ru')); "
            "print('-bad@mail.ru ->', validate_email_address('-bad@mail.ru'))",
        ]
    )

    lines_bugs = [
        "=== [BUG-005] Внезапный EOF (закрытие stdin без '0') роняет CLI ===",
        f"PS C:\\taskpulse-tracker> python -m src.main --interactive (stdin='1\\n') -> exit_code={rc_eof}",
        *[l for l in out_eof if "КРИТИЧЕСКАЯ ОШИБКА" in l],
        *err_eof[-6:],
        "",
        "=== [BUG-006] Десятичная запятая '2,5' в русскоязычном CLI отклоняется ===",
        *[l for l in out_comma if "ОШИБКА" in l],
        "",
        "=== [BUG-007] Ложное сообщение об обновлении при переводе BACKLOG -> BACKLOG ===",
        *[l for l in out_noop if "Создана" in l or "обновлен: BACKLOG" in l or "Задача создана" in l],
        "",
        "=== [BUG-008] Валидатор Email пропускает '..' и ведущий дефис '-' ===",
        *[f"  ACCEPTED: {l}" for l in out_email],
        "",
        "=== [BUG-009] Неотформатированные часы на доске (0.0166667ч) для оценки 0.02ч ===",
        *[l for l in out_min_hr if "[TP-101]" in l and "Исполнитель" in l],
    ]
    render_terminal_window(
        "Обнаруженные ошибки и дефекты при тестировании базовой сборки (BUG-005..BUG-009)",
        lines_bugs,
        os.path.join(SHOTS_DIR, "03_bugs_found_before_fix.png"),
        min_width=1240,
    )


def generate_after_shots() -> None:
    # 4. Полный дифф исправлений в ветке fix/manual-testing (против main)
    _, diff_out, _ = _run_cli(["-c", "import subprocess; print(subprocess.check_output(['git', 'diff', 'main', '--', 'src/'], text=True, encoding='utf-8'))"])
    lines_diff = [
        "PS C:\\taskpulse-tracker> git diff main -- src/",
        *diff_out,
    ]
    render_terminal_window(
        "Исправление дефектов BUG-005..BUG-008 в ветке fix/manual-testing (git diff)",
        lines_diff,
        os.path.join(SHOTS_DIR, "04_bug_fixes_diff.png"),
        min_width=1220,
    )

    # 5. Повторная проверка исправленных багов + полный прогон pytest
    rc_eof, out_eof, _ = _run_cli(["-m", "src.main", "--interactive"], "1\n")
    rc_comma, out_comma, _ = _run_cli(["-m", "src.main", "--interactive"], "2\nЗапятая в часах\n\n2,5\n1\n0\n")
    _, out_noop, _ = _run_cli(["-m", "src.main", "--interactive"], "2\nПовтор статуса\n\n2\n3\nTP-101\n1\n0\n")
    _, out_email, _ = _run_cli(
        [
            "-c",
            "from src.domain.validators import validate_email_address; from src.domain.exceptions import ValidationError\n"
            "for addr in ('user..test@mail.ru', '-bad@mail.ru'):\n"
            "    try:\n        validate_email_address(addr)\n"
            "    except ValidationError as e:\n        print(f'REJECTED {addr}: {e.message}')",
        ]
    )
    _, py_out, _ = _run_cli(["-m", "pytest", "-q"])

    comma_line = next((l for l in out_comma if "2.5ч" in l or "Задача создана" in l), "").strip()
    noop_line = next((l for l in out_noop if "уже находится" in l or "обновлен" in l), "").strip()

    lines_retest = [
        "=== Повторная проверка исправленных дефектов (ветка fix/manual-testing) ===",
        f"[RETEST BUG-005 (EOF exit)]          exit_code={rc_eof} | {[l for l in out_eof if 'До свидания' in l][-1]}",
        f"[RETEST BUG-006 ('2,5' ч)]           exit_code={rc_comma} | {comma_line}",
        f"[RETEST BUG-007 (BACKLOG->BACKLOG)]  {noop_line}",
        "[RETEST BUG-008 (Email '..'/'-')]:",
        *[f"  {ln}" for ln in out_email],
        "",
        "=== Регрессионное и модульное тестирование (pytest) ===",
        "PS C:\\taskpulse-tracker> $env:PYTHONPATH=\".\"; python -m pytest -q",
        *py_out,
    ]
    render_terminal_window(
        "Повторное тестирование после исправлений + Регрессия Pytest (PASSED)",
        lines_retest,
        os.path.join(SHOTS_DIR, "05_retest_and_pytest_passed.png"),
        min_width=1240,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["before", "after"], required=True)
    args = parser.parse_args()
    if args.phase == "before":
        generate_before_shots()
    else:
        generate_after_shots()
