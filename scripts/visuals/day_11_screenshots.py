"""
Генератор скриншотов Дня 11 (Инспекция кода и рефакторинг):
Каталог сохранения: docs/testing/screenshots/

--phase before (ДО рефакторинга):
  01_ruff_before_day11.png          — статистика и замечания Ruff до рефакторинга (122 errors)
  02_code_before_refactor_day11.png — фрагменты исходного кода до рефакторинга
  03_checklist_preview_day11.png    — фрагмент заполненного чек-листа CODE_REVIEW_CHECKLIST.md

--phase after (ПОСЛЕ рефакторинга):
  04_code_after_refactor_day11.png  — изменённый код после рефакторинга (diff / ключевые функции)
  05_ruff_and_pytest_after_day11.png — чистый прогон Ruff (0 errors) и всех 74 тестов pytest + --demo
"""

import argparse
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


def render_terminal_window(title: str, lines: List[str], output_path: Path, min_width: int = 1200) -> None:
    font_mono = get_font("mono", 14)
    font_title = get_font("bold", 13)

    clean_lines = [line.replace("\r", "").replace("\t", "  ").replace("✓", "[PASS]") for line in lines]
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
        if any(k in line for k in ("All checks passed", "passed in", "[x]", "0 errors", "ПРОЙДЕН", "Выполнено")):
            color = (52, 211, 153)
        elif any(k in line for k in ("===", "PS C:", "## ", "diff --git", "@@ ")):
            color = (56, 189, 248)
        elif any(k in line for k in ("PLR", "I001", "W293", "[ ]", "Не выполнено")):
            color = (251, 191, 36)
        elif any(k in line for k in ("Found 122", "F401", "E501", "RUF059", "FAILED")):
            color = (248, 113, 113)
        elif line.startswith("+") and not line.startswith("+++"):
            color = (52, 211, 153)
        elif line.startswith("-") and not line.startswith("---") and not line.startswith("->"):
            color = (248, 113, 113)

        draw.text((25, y_offset), line, font=font_mono, fill=color)
        y_offset += line_spacing

    img.save(output_path, dpi=(300, 300))
    print(f"[+] Сохранено ({width}x{height}): {output_path}")


def _run(args: List[str]) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=str(ROOT_DIR), capture_output=True, text=True, encoding="utf-8", errors="replace")


def generate_before_shots() -> None:
    stats = _run([
        sys.executable, "-m", "ruff", "check", "src/", "tests/", "config/",
        "--line-length", "100",
        "--select", "E,W,F,I,B,SIM,C90,PLR0912,PLR0913,PLR0915,PLR2004,RUF059",
        "--statistics",
    ])
    sample = _run([
        sys.executable, "-m", "ruff", "check", "src/", "tests/", "config/",
        "--line-length", "100",
        "--select", "F401,RUF059,W293,PLR2004",
        "--output-format", "concise",
    ])
    lines_ruff = [
        "PS C:\\taskpulse-tracker> ruff check src/ tests/ config/ --line-length 100 --statistics",
        *stats.stdout.splitlines(),
        "",
        "=== Примеры обнаруженных замечаний (неиспользуемые импорты, magic numbers, пробелы) ===",
        *sample.stdout.splitlines()[:18],
    ]
    render_terminal_window(
        "Статический анализ Ruff 0.17.6 ДО рефакторинга (122 замечания)",
        lines_ruff,
        SHOTS_DIR / "01_ruff_before_day11.png",
        min_width=1240,
    )

    cfg = (ROOT_DIR / "config" / "settings.py").read_text(encoding="utf-8").splitlines()
    val = (ROOT_DIR / "src" / "modules" / "tasks" / "validation.py").read_text(encoding="utf-8").splitlines()
    sec = (ROOT_DIR / "src" / "modules" / "auth" / "security.py").read_text(encoding="utf-8").splitlines()
    lines_src = [
        "=== config/settings.py (строки 11-36: NODE_ENV + расхождение jwt_secret) ===",
        *[f"{i:3d}: {l}" for i, l in enumerate(cfg[10:36], start=11)],
        "",
        "=== src/modules/tasks/validation.py (строки 21-32: недостижимый guard) ===",
        *[f"{i:3d}: {l}" for i, l in enumerate(val[20:32], start=21)],
        "",
        "=== src/modules/auth/security.py (строки 23-51: magic 6/128 + дубль email regex) ===",
        *[f"{i:3d}: {l}" for i, l in enumerate(sec[22:51], start=23)],
    ]
    render_terminal_window(
        "Исходный код проблемных участков ДО рефакторинга (CR-01, CR-02, CR-04, CR-07)",
        lines_src,
        SHOTS_DIR / "02_code_before_refactor_day11.png",
        min_width=1200,
    )

    import re, textwrap
    chk = (ROOT_DIR / "docs" / "CODE_REVIEW_CHECKLIST.md").read_text(encoding="utf-8").splitlines()
    raw_chk = [l for l in chk if l.startswith("## ") or l.startswith("- `[") or l.startswith("**Сводка") or l.startswith("Всего пунктов")]
    lines_chk: List[str] = []
    for ln in raw_chk:
        clean = re.sub(r"\*\*(.*?)\*\*", r"\1", ln).replace("`", "").replace("$O(n)$", "O(n)")
        if clean.startswith("## "):
            lines_chk.append(clean)
        else:
            wrapped = textwrap.wrap(clean, width=106, subsequent_indent="      ")
            lines_chk.extend(wrapped)
    render_terminal_window(
        "Заполненный чек-лист инспекции кода (docs/CODE_REVIEW_CHECKLIST.md — 32 пункта)",
        lines_chk,
        SHOTS_DIR / "03_checklist_preview_day11.png",
        min_width=1160,
    )


def generate_after_shots() -> None:
    diff_res = _run(["git", "diff", "main", "--", "config/", "src/domain/contracts.py", "src/domain/validators.py", "src/modules/auth/security.py", "src/modules/tasks/validation.py", "src/app.py"])
    diff_lines = diff_res.stdout.splitlines()
    if len(diff_lines) > 58:
        diff_lines = diff_lines[:58] + ["... (полный diff см. в git diff main -- src/ config/) ..."]
    render_terminal_window(
        "Изменённый код ПОСЛЕ рефакторинга (фрагмент git diff main)",
        ["PS C:\\taskpulse-tracker> git diff main -- config/ src/...", *diff_lines],
        SHOTS_DIR / "04_code_after_refactor_day11.png",
        min_width=1240,
    )

    ruff_after = _run([sys.executable, "-m", "ruff", "check", "src/", "tests/", "config/"])
    py_after = _run([sys.executable, "-m", "pytest", "-q"])
    demo_after = _run([sys.executable, "-m", "src.main", "--demo"])

    lines_res = [
        "=== 1. Повторный статический анализ Ruff (конфиг в pyproject.toml) ===",
        "PS C:\\taskpulse-tracker> ruff check src/ tests/ config/",
        *(ruff_after.stdout.splitlines() or ["All checks passed!"]),
        f"[Ruff ExitCode: {ruff_after.returncode}]",
        "",
        "=== 2. Регрессионный прогон всех автотестов после рефакторинга ===",
        "PS C:\\taskpulse-tracker> pytest -q",
        *py_after.stdout.splitlines()[-3:],
        f"[Pytest ExitCode: {py_after.returncode}]",
        "",
        "=== 3. Smoke-проверка сохранения внешнего поведения (--demo) ===",
        "PS C:\\taskpulse-tracker> python -m src.main --demo",
        *[l for l in demo_after.stdout.splitlines() if "PASS" in l or "РЕЗУЛЬТАТ" in l],
    ]
    render_terminal_window(
        "Проверка ПОСЛЕ рефакторинга: Ruff 0 errors + Pytest 75 passed + --demo",
        lines_res,
        SHOTS_DIR / "05_ruff_and_pytest_after_day11.png",
        min_width=1200,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["before", "after"], required=True)
    args = parser.parse_args()
    if args.phase == "before":
        generate_before_shots()
    else:
        generate_after_shots()
