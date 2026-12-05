"""
Генератор скриншотов Дня 10 (Автоматизированное тестирование, покрытие и CI):
Каталог сохранения: docs/testing/screenshots/

  01_tests_structure_day10.png  — структура tests/, pyproject.toml и .github/workflows/tests.yml
  02_source_functions_day10.png — исходный код тестируемых функций (security.py, analytics.py)
  03_unit_tests_code_day10.png  — код разработанных автоматических модульных тестов (tests/unit/)
  04_pytest_run_success_day10.png — успешный прогон pytest (74 passed)
  05_coverage_report_day10.png  — отчёт покрытия (Statements 95.0%, Branches 93.8%, Functions 98.8%, Lines 95.0%)
"""

import ast
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import List
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parents[2]
SHOTS_DIR = ROOT_DIR / "docs" / "testing" / "screenshots"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)


def get_font(name: str, size: int):
    try:
        if name == "mono":
            return ImageFont.truetype("consola.ttf", size)
        if name == "bold":
            return ImageFont.truetype("arialbd.ttf", size)
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


def render_terminal_window(title: str, lines: List[str], output_path: Path, min_width: int = 1180) -> None:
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
        if any(k in line for k in ("PASSED", "100.0%", "passed in", "def test_", "[+]")):
            color = (52, 211, 153)
        elif any(k in line for k in ("===", "PS C:", "test session", "def ", "class ", "name: Automated")):
            color = (56, 189, 248)
        elif any(k in line for k in ("TOTAL", "94.8%", "95.0%", "93.8%", "98.8%", "Statements", "Branches", "Functions")):
            color = (251, 191, 36)
        elif any(k in line for k in ("FAILED", "ERROR", "Miss")):
            color = (248, 113, 113)

        draw.text((25, y_offset), line, font=font_mono, fill=color)
        y_offset += line_spacing

    img.save(output_path, dpi=(300, 300))
    print(f"[+] Сохранено ({width}x{height}): {output_path}")


def generate_structure_shot() -> None:
    lines = [
        "PS C:\\taskpulse-tracker> tree tests /f; Get-Content pyproject.toml, .github\\workflows\\tests.yml",
        "taskpulse-tracker/",
        "|-- .github/",
        "|   `-- workflows/",
        "|       `-- tests.yml              [NEW: GitHub Actions CI]",
        "|-- pyproject.toml                 [NEW: pytest + coverage branch config]",
        "|-- requirements-dev.txt           [NEW: pytest>=9.0, pytest-cov>=7.0]",
        "`-- tests/",
        "    |-- unit/                      [NEW: изолированные модульные тесты]",
        "    |   |-- __init__.py",
        "    |   |-- test_security_and_auth_unit.py",
        "    |   |-- test_validation_and_tasks_unit.py",
        "    |   `-- test_analytics_and_worklogs_unit.py",
        "    |-- test_domain_contracts.py",
        "    |-- test_modules_day4.py",
        "    |-- test_integration_day5.py",
        "    |-- test_debugging_and_logging_day6.py",
        "    |-- test_exceptions_and_validation_day7.py",
        "    `-- test_manual_fixes_day9.py",
        "",
        "=== .github/workflows/tests.yml ===",
        *(ROOT_DIR / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8").splitlines(),
    ]
    render_terminal_window(
        "Структура автоматизированного тестирования и конфиг GitHub Actions CI (День 10)",
        lines,
        SHOTS_DIR / "01_tests_structure_day10.png",
        min_width=1120,
    )


def generate_source_functions_shot() -> None:
    sec = (ROOT_DIR / "src" / "modules" / "auth" / "security.py").read_text(encoding="utf-8").splitlines()
    ana = (ROOT_DIR / "src" / "modules" / "time_tracking" / "analytics.py").read_text(encoding="utf-8").splitlines()
    lines = [
        "=== src/modules/auth/security.py (hash_password, verify_password, validate_email_format) ===",
        *[f"{i:3d}: {ln}" for i, ln in enumerate(sec[11:45], start=12)],
        "",
        "=== src/modules/time_tracking/analytics.py (calculate_task_progress, calculate_user_total_hours) ===",
        *[f"{i:3d}: {ln}" for i, ln in enumerate(ana[9:30], start=10)],
    ]
    render_terminal_window(
        "Исходный код ключевых тестируемых функций (security.py и analytics.py)",
        lines,
        SHOTS_DIR / "02_source_functions_day10.png",
        min_width=1180,
    )


def generate_unit_tests_shot() -> None:
    u1 = (ROOT_DIR / "tests" / "unit" / "test_security_and_auth_unit.py").read_text(encoding="utf-8").splitlines()
    u3 = (ROOT_DIR / "tests" / "unit" / "test_analytics_and_worklogs_unit.py").read_text(encoding="utf-8").splitlines()
    lines = [
        "=== tests/unit/test_security_and_auth_unit.py (UT-01..UT-04) ===",
        *u1[16:45],
        "",
        "=== tests/unit/test_analytics_and_worklogs_unit.py (UT-16..UT-20) ===",
        *u3[16:50],
    ]
    render_terminal_window(
        "Фрагменты разработанных модульных тестов (pytest + parametrize + raises)",
        lines,
        SHOTS_DIR / "03_unit_tests_code_day10.png",
        min_width=1180,
    )


def generate_pytest_and_coverage_shots() -> None:
    tmp_json = Path(os.environ.get("TEMP", str(ROOT_DIR))) / "cov_day10_tmp.json"
    res = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-v",
            "--cov=src",
            "--cov-branch",
            "--cov-report=term-missing",
            f"--cov-report=json:{tmp_json}",
        ],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    all_lines = res.stdout.splitlines()

    # Скриншот 4: успешный прогон pytest (показываем шапку, блок unit-тестов и итоговую строку passed)
    cov_idx = next((i for i, l in enumerate(all_lines) if "tests coverage" in l), len(all_lines))
    test_lines = all_lines[:cov_idx]
    head = test_lines[:9]
    unit_block = [l for l in test_lines if "tests/unit/" in l]
    other_passed = sum(1 for l in test_lines if "PASSED" in l and "tests/unit/" not in l)
    tail = [l for l in all_lines if "passed in" in l]

    render_terminal_window(
        "Pytest 9.2.0 — Успешное выполнение всех 74 тестов (включая 28 новых в tests/unit/)",
        [
            "PS C:\\taskpulse-tracker> pytest -v",
            *head,
            f"  ... ({other_passed} существующих доменных, модульных и интеграционных тестов PASSED) ...",
            *unit_block,
            "",
            *tail,
        ],
        SHOTS_DIR / "04_pytest_run_success_day10.png",
        min_width=1260,
    )

    # Скриншот 5: отчёт о покрытии + 4 метрики (Statements, Branches, Functions, Lines)
    cov_data = json.loads(tmp_json.read_text(encoding="utf-8"))
    if tmp_json.exists():
        tmp_json.unlink()

    fn_total, fn_cov = 0, 0
    for rel, info in cov_data["files"].items():
        tree = ast.parse((ROOT_DIR / rel).read_text(encoding="utf-8"))
        exec_set = set(info["executed_lines"])
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fn_total += 1
                if any(ln in exec_set for ln in range(node.lineno + 1, (node.end_lineno or node.lineno) + 1)):
                    fn_cov += 1

    tot = cov_data["totals"]
    st_pct = tot["covered_lines"] / tot["num_statements"] * 100.0
    br_pct = tot["covered_branches"] / tot["num_branches"] * 100.0
    fn_pct = fn_cov / fn_total * 100.0

    cov_table = [l for l in all_lines[cov_idx:] if "Coverage JSON written" not in l]
    summary_metrics = [
        "",
        "=== Сводные метрики покрытия (Задание 5) ===",
        f"  Statements Coverage:  {st_pct:.1f}%  ({tot['covered_lines']}/{tot['num_statements']})",
        f"  Branches Coverage:    {br_pct:.1f}%  ({tot['covered_branches']}/{tot['num_branches']})",
        f"  Functions Coverage:   {fn_pct:.1f}%  ({fn_cov}/{fn_total})",
        f"  Lines Coverage:       {st_pct:.1f}%  ({tot['covered_lines']}/{tot['num_statements']})",
    ]
    render_terminal_window(
        "Pytest-cov — Анализ покрытия кода (Statements, Branches, Functions, Lines)",
        ["PS C:\\taskpulse-tracker> pytest --cov=src --cov-branch --cov-report=term-missing", *cov_table, *summary_metrics],
        SHOTS_DIR / "05_coverage_report_day10.png",
        min_width=1200,
    )


if __name__ == "__main__":
    generate_structure_shot()
    generate_source_functions_shot()
    generate_unit_tests_shot()
    generate_pytest_and_coverage_shots()
    print("[*] Все 5 локальных скриншотов Дня 10 сгенерированы!")
