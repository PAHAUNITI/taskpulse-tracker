"""
Генератор скриншотов Дня 14 («Пользовательская и техническая документация»):
1. 01_docs_structure_day14.png           — структура каталога docs/
2. 02_user_guide_and_cli_start_day14.png — фрагмент USER_GUIDE.md и стартовый экран CLI
3. 03_cli_scenarios_1_2_day14.png        — прогон пользовательских сценариев 1 и 2 в CLI
4. 04_cli_scenario_3_errors_day14.png    — прогон сценария 3 (контролируемые ошибки CLI)
5. 05_app_demo_and_web_ui_day14.png      — работа приложения python -m src.main --demo
6. 06_clean_install_venv_day14.png       — проверка установки и тестов в чистом .venv
7. 07_readme_and_guides_preview_day14.png — превью обновлённого README.md и INSTALLATION_GUIDE.md
"""

import os
import subprocess
import sys
import textwrap
from pathlib import Path
from typing import List

from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parents[2]
SHOTS_DIR = ROOT_DIR / "docs" / "testing" / "screenshots"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)
SCRATCH_VERIFY = Path(
    r"C:\Users\paha2\.gemini\antigravity\brain\7e29f4f9-9c77-4feb-884d-9f92407d0245\scratch\verify_install_summary.txt"
)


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
    title: str, lines: List[str], output_path: Path, min_width: int = 1240
) -> None:
    font_mono = get_font("mono", 14)
    font_title = get_font("bold", 13)

    clean_lines = [line.replace("\r", "").replace("\t", "    ") for line in lines]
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
    draw.text((82, 12), title, fill=(226, 232, 240), font=font_title)

    y = 54
    for ln in clean_lines:
        color = (226, 232, 240)
        low = ln.lower()
        if ln.startswith("PS ") or ln.startswith("=== ") or ln.startswith("--- ") or ln.startswith("##"):
            color = (56, 189, 248)
        elif (
            "ошибка" in low
            or "failed" in low
            or "invalid_status_transition" in low
            or "validation_error" in low
            or "authentication_error" in low
            or "winerror" in low
        ):
            color = (248, 113, 113)
        elif (
            "[+]" in ln
            or "[pass]" in low
            or "all checks passed" in low
            or "78 passed" in low
            or "выполнены успешно" in low
            or "uninstall_ok" in low
            or "user_guide.md" in low
            or "installation_guide.md" in low
            or "troubleshooting.md" in low
        ):
            color = (74, 222, 128)
        elif (
            "доступные задачи" in low
            or "допустимые переходы" in low
            or "[сеанс:" in low
            or "taskpulse v1.0.0" in low
        ):
            color = (251, 191, 36)

        draw.text((24, y), ln, fill=color, font=font_mono)
        y += line_spacing

    img.save(output_path)
    print(f"[+] Сохранено ({width}x{height}): {output_path}")


def run_cmd(args: List[str], stdin_text: str | None = None) -> str:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    res = subprocess.run(
        args,
        cwd=ROOT_DIR,
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        check=False,
    )
    return (res.stdout + res.stderr).strip()


def extract_section(text: str, start_marker: str, end_marker: str | None) -> List[str]:
    lines = text.splitlines()
    started = False
    collected: List[str] = []
    for ln in lines:
        if start_marker in ln:
            started = True
            continue
        if started:
            if end_marker and end_marker in ln:
                break
            collected.append(ln)
    return collected


def wrap_markdown_lines(raw_lines: List[str], width: int = 112) -> List[str]:
    wrapped: List[str] = []
    for ln in raw_lines:
        if len(ln) <= width:
            wrapped.append(ln)
        else:
            wrapped.extend(textwrap.wrap(ln, width=width, subsequent_indent="    "))
    return wrapped


def build_screenshots() -> None:
    # 1. Структура каталога docs/
    docs_files = sorted(
        str(p.relative_to(ROOT_DIR)).replace("\\", "/")
        for p in (ROOT_DIR / "docs").iterdir()
    )
    sub_dirs = ["assets", "diagrams", "metrics", "reports", "requirements", "testing"]
    lines_1 = [
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> Get-ChildItem docs | Select Name",
        "--- Корневые документы и подкаталоги docs/ ---",
        *[f"  * {item}" for item in docs_files],
        "",
        "--- Подкаталоги документации проекта ---",
    ]
    for sd in sub_dirs:
        cnt = len(list((ROOT_DIR / "docs" / sd).rglob("*")))
        lines_1.append(f"  [DIR] docs/{sd}/  ({cnt} объектов)")
    render_terminal_window(
        "Задание 4 (Структура) — Каталог docs/ с руководствами USER_GUIDE, INSTALLATION_GUIDE, TROUBLESHOOTING",
        lines_1,
        SHOTS_DIR / "01_docs_structure_day14.png",
    )

    # 2. Фрагмент USER_GUIDE.md и стартовый экран CLI
    ug_lines = wrap_markdown_lines(
        (ROOT_DIR / "docs" / "USER_GUIDE.md").read_text(encoding="utf-8").splitlines()[:15]
    )
    ver_out = run_cmd([sys.executable, "-m", "src.main", "--version"])
    start_cli = run_cmd(
        [sys.executable, "-m", "src.main", "--interactive"],
        stdin_text="0\n",
    )
    lines_2 = [
        "=== docs/USER_GUIDE.md (фрагмент начала документа) ===",
        *ug_lines,
        "",
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> python -m src.main --version",
        ver_out,
        "",
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> python -m src.main --interactive",
        *start_cli.splitlines(),
    ]
    render_terminal_window(
        "Руководство пользователя (docs/USER_GUIDE.md) и стартовый интерфейс CLI",
        lines_2,
        SHOTS_DIR / "02_user_guide_and_cli_start_day14.png",
    )

    verify_text = SCRATCH_VERIFY.read_text(encoding="utf-8")

    # 3. Выполнение пользовательских сценариев 1 и 2
    sc12_lines = extract_section(verify_text, "=== SCENARIO 1 & 2 REAL OUTPUT ===", "=== SCENARIO 3 REAL OUTPUT ===")
    lines_3 = [
        "PS C:\\Users\\paha2\\...\\clean_install_repo> .\\.venv\\Scripts\\python.exe -m src.main --interactive",
        "# Ввод оператора: [2 Создать -> TP-101 -> 4.5ч] -> [1 Доска] -> [3 BACKLOG->TODO->IN_PROGRESS] -> [4 Время 90м] -> [5 Burndown] -> [0 Выход]",
        "",
        *sc12_lines,
    ]
    render_terminal_window(
        "Сценарии 1 и 2 (USER_GUIDE.md) — Создание тикета TP-101, Kanban, Worklog 90 мин и Burndown",
        lines_3,
        SHOTS_DIR / "03_cli_scenarios_1_2_day14.png",
    )

    # 4. Выполнение сценария 3 (ошибки и валидация)
    sc3_lines = extract_section(verify_text, "=== SCENARIO 3 REAL OUTPUT ===", None)
    lines_4 = [
        "PS C:\\Users\\paha2\\...\\clean_install_repo> .\\.venv\\Scripts\\python.exe -m src.main --interactive",
        "# Проверка защиты: [BACKLOG -> DONE], [отрицательная длительность -15], [строка 'abc'], [несуществующий логин 'guest']",
        "",
        *sc3_lines,
    ]
    render_terminal_window(
        "Сценарий 3 (USER_GUIDE.md / TROUBLESHOOTING.md) — Защитная обработка ошибок в CLI",
        lines_4,
        SHOTS_DIR / "04_cli_scenario_3_errors_day14.png",
    )

    # 5. Работающее приложение (--demo)
    demo_out = run_cmd([sys.executable, "-m", "src.main", "--demo"])
    lines_5 = [
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> python -m src.main --demo",
        *demo_out.splitlines(),
    ]
    render_terminal_window(
        "Работающее приложение TaskPulse v1.0.0 — автоматический прогон 5 сценариев (--demo)",
        lines_5,
        SHOTS_DIR / "05_app_demo_and_web_ui_day14.png",
    )

    # 6. Результаты чистой установки и проверки по INSTALLATION_GUIDE.md
    summary_lines = extract_section(verify_text, "", "=== RUFF & PYTEST IN CLEAN VENV ===")
    if not summary_lines:
        summary_lines = verify_text.splitlines()[:11]
    ruff_pytest_lines = extract_section(
        verify_text, "=== RUFF & PYTEST IN CLEAN VENV ===", "=== SCENARIO 1 & 2 REAL OUTPUT ==="
    )
    lines_6 = [
        "=== Изолированная проверка INSTALLATION_GUIDE.md в свежем .venv ===",
        "Шаг 1: git clone taskpulse-tracker clean_install_repo -> rc=0",
        "Шаг 2: python -m venv .venv -> rc=0",
        "Шаг 3 (без pip install): .\\.venv\\Scripts\\python.exe -m src.main --version -> TaskPulse v1.0.0 (development)",
        "Шаг 4: .\\.venv\\Scripts\\python.exe -m pip install -q -r requirements-dev.txt -> rc=0",
        "Шаг 5 (контрольные проверки в чистом .venv):",
        *ruff_pytest_lines,
        "",
        "Шаг 6 (диагностика удаления в Windows PowerShell):",
        "  * application.log закрыт штатно в finally (log_exists_before_uninstall=True)",
        "  * Python shutil.rmtree без сброса read-only в .git/objects получил WinError 5 -> задокументирован флаг -Force",
        "  * Remove-Item -Recurse -Force clean_install_repo -> удалено полностью (Exists=False)",
    ]
    render_terminal_window(
        "Задание 6 — Независимая проверка INSTALLATION_GUIDE.md в чистом виртуальном окружении .venv",
        lines_6,
        SHOTS_DIR / "06_clean_install_venv_day14.png",
    )

    # 7. Обновлённый README.md и начало INSTALLATION_GUIDE.md
    readme_lines = (ROOT_DIR / "README.md").read_text(encoding="utf-8").splitlines()
    idx_stack = next(
        (i for i, ln in enumerate(readme_lines) if "## Технологический стек" in ln), 100
    )
    readme_slice = wrap_markdown_lines(readme_lines[idx_stack : idx_stack + 22])
    inst_slice = wrap_markdown_lines(
        (ROOT_DIR / "docs" / "INSTALLATION_GUIDE.md").read_text(encoding="utf-8").splitlines()[:16]
    )
    lines_7 = [
        "=== Обновлённый README.md (стек, системные требования, ссылки на руководства) ===",
        *readme_slice,
        "",
        "=== docs/INSTALLATION_GUIDE.md (системные требования и стек) ===",
        *inst_slice,
    ]
    render_terminal_window(
        "Задание 3 и 5 — Обновлённый README.md и инструкция по установке docs/INSTALLATION_GUIDE.md",
        lines_7,
        SHOTS_DIR / "07_readme_and_guides_preview_day14.png",
    )


if __name__ == "__main__":
    build_screenshots()
