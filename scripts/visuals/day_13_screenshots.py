"""
Генератор скриншотов Дня 13 («Управление версиями, стратегии ветвления и подготовка релиза v1.0»):
1. 01_git_branches_log_day13.png     — ветки (git branch -a) и граф коммитов Git Flow
2. 02_git_conflict_before_day13.png  — воспроизведение реального merge-конфликта и маркеры
3. 03_git_conflict_resolved_day13.png — ручное разрешение конфликта и завершение merge
4. 04_github_pr_merged_day13.png     — скриншот объединённого Pull Request #2 и Code Review
5. 05_release_checks_tag_day13.png   — предрелизные проверки (ruff/pytest/--version) и тег v1.0.0
6. 06_github_pages_live_day13.png    — живой статический прототип Web UI на GitHub Pages
"""

import shutil
import subprocess
import sys
from pathlib import Path
from typing import List

from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parents[2]
SHOTS_DIR = ROOT_DIR / "docs" / "testing" / "screenshots"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)

SCRATCH_DIR = Path(
    r"C:\Users\paha2\.gemini\antigravity\brain\7e29f4f9-9c77-4feb-884d-9f92407d0245\scratch"
)
BROWSER_DIR = Path(
    r"C:\Users\paha2\.gemini\antigravity\brain\7e29f4f9-9c77-4feb-884d-9f92407d0245\browser_evidence\f313dfcb-6f8b-4d84-bba4-e7541d53488c"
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
        if ln.startswith("PS ") or ln.startswith("=== ") or ln.startswith("--- "):
            color = (56, 189, 248)
        elif (
            "conflict" in low
            or "both modified:" in low
            or ln.startswith("<<<<<<<")
            or ln.startswith("=======")
            or ln.startswith(">>>>>>>")
            or "automatic merge failed" in low
        ):
            color = (248, 113, 113)
        elif (
            "all checks passed" in low
            or "78 passed" in low
            or "v1.0.0" in low
            or "merge made" in low
            or "* main" in low
            or "origin/main" in low
            or "release/1.0.0" in low
        ):
            color = (74, 222, 128)
        elif ln.startswith("tag ") or "tagger:" in low or ln.startswith("* ") or "| *" in ln:
            color = (251, 191, 36)

        draw.text((24, y), ln, fill=color, font=font_mono)
        y += line_spacing

    img.save(output_path)
    print(f"[+] Сохранено ({width}x{height}): {output_path}")


def run_cmd(args: List[str]) -> str:
    res = subprocess.run(
        args,
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return (res.stdout + res.stderr).strip()


def build_screenshots() -> None:
    # 1. Ветки и граф коммитов Git Flow
    branches_out = run_cmd(["git", "branch", "-a"])
    graph_out = run_cmd(
        ["git", "log", "--oneline", "--graph", "--decorate", "-n", "16", "--all"]
    )
    lines_1 = [
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> git branch -a",
        *branches_out.splitlines(),
        "",
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> git log --oneline --graph --decorate -n 16 --all",
        *graph_out.splitlines(),
    ]
    render_terminal_window(
        "TaskPulse Git Flow — Ветки и граф коммитов (main, develop, feature/*, release/1.0.0)",
        lines_1,
        SHOTS_DIR / "01_git_branches_log_day13.png",
    )

    # 2. Намеренный merge-конфликт (Задание 5: до разрешения)
    before_txt = (SCRATCH_DIR / "conflict_before.txt").read_text(encoding="utf-8")
    render_terminal_window(
        "Задание 5 — Конфликт слияния в docs/RELEASE_NOTES.md (маркеры <<<<<<< / ======= / >>>>>>>)",
        before_txt.splitlines(),
        SHOTS_DIR / "02_git_conflict_before_day13.png",
    )

    # 3. Разрешение конфликта (Задание 5: после ручного исправления и merge-коммита)
    resolved_txt = (SCRATCH_DIR / "conflict_resolved.txt").read_text(encoding="utf-8")
    render_terminal_window(
        "Задание 5 — Ручное разрешение конфликта и завершение merge (b4ea9e8)",
        resolved_txt.splitlines(),
        SHOTS_DIR / "03_git_conflict_resolved_day13.png",
    )

    # 4. Браузерный скриншот объединённого PR #2 + Code Review
    pr_src = BROWSER_DIR / "final_step_18.png"
    pr_dst = SHOTS_DIR / "04_github_pr_merged_day13.png"
    if pr_src.exists():
        shutil.copy2(pr_src, pr_dst)
        print(f"[+] Скопирован браузерный скриншот PR #2: {pr_dst}")

    # 5. Предрелизные проверки и аннотированный тег v1.0.0
    ruff_out = run_cmd(["ruff", "check", "src/", "tests/", "config/"])
    pytest_out = run_cmd(["pytest", "-q"])
    ver_out = run_cmd([sys.executable, "-m", "src.main", "--version"])
    tag_out = run_cmd(["git", "tag"])
    show_out = run_cmd(["git", "show", "v1.0.0", "--stat"])
    lines_5 = [
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> ruff check src/ tests/ config/",
        *ruff_out.splitlines(),
        "",
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> pytest -q",
        *pytest_out.splitlines(),
        "",
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> python -m src.main --version",
        *ver_out.splitlines(),
        "",
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> git tag",
        *tag_out.splitlines(),
        "",
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> git show v1.0.0 --stat",
        *show_out.splitlines(),
    ]
    render_terminal_window(
        "Подготовка релиза v1.0.0 — Финальные проверки (Ruff, Pytest, --version) и Git Tag",
        lines_5,
        SHOTS_DIR / "05_release_checks_tag_day13.png",
    )

    # 6. Браузерный скриншот опубликованного статического прототипа на GitHub Pages
    pages_src = BROWSER_DIR / "final_step_8.png"
    pages_dst = SHOTS_DIR / "06_github_pages_live_day13.png"
    if pages_src.exists():
        shutil.copy2(pages_src, pages_dst)
        print(f"[+] Скопирован браузерный скриншот GitHub Pages: {pages_dst}")

    # 7. Браузерный скриншот опубликованного GitHub Release v1.0.0
    rel_src = BROWSER_DIR / "final_step_34.png"
    rel_dst = SHOTS_DIR / "07_github_release_day13.png"
    if rel_src.exists():
        shutil.copy2(rel_src, rel_dst)
        print(f"[+] Скопирован браузерный скриншот GitHub Release: {rel_dst}")


if __name__ == "__main__":
    build_screenshots()
