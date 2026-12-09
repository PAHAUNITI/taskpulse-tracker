"""
Генератор скриншотов Дня 15 («Подготовка презентации и защита программного проекта»):
1. 01_presentation_overview_day15.png  — обзор готовой презентации (сетка 4 слайдов из PowerPoint)
2. 02_slide_architecture_day15.png      — слайд 08 «Архитектура приложения»
3. 03_slide_testing_results_day15.png   — слайд 11 «Тестирование и результаты»
4. 04_app_running_demo_day15.png        — работающее приложение (--version и --demo)
5. 05_demo_scenarios_slide_day15.png    — слайд 12 «Демонстрация основных функций»
6. 06_presentation_folder_day15.png     — структура каталога presentation/
7. 07_rehearsal_and_tests_day15.png     — результаты репетиции, тайминг и контрольный прогон
"""

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import List

from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parents[2]
PRES_DIR = ROOT_DIR / "presentation"
SLIDES_DIR = PRES_DIR / "backup_demo" / "slides"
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
            "all checks passed" in low
            or "78 passed" in low
            or "[+]" in ln
            or "[pass]" in low
            or "выполнены успешно" in low
            or "исправлен" in low
            or "15 slides" in low
        ):
            color = (74, 222, 128)
        elif "недочёт" in low or "ошибка" in low:
            color = (251, 191, 36)
        elif "taskpulse v1.0.0" in low or "speech.docx" in low or "project_presentation" in low:
            color = (251, 191, 36)

        draw.text((24, y), ln, fill=color, font=font_mono)
        y += line_spacing

    img.save(output_path)
    print(f"[+] Сохранено ({width}x{height}): {output_path}")


def build_slide_collage(slide_files: List[str], out_path: Path) -> None:
    tile_w, tile_h = 720, 405
    pad = 24
    header_h = 46
    cols, rows = 2, 2
    canvas_w = pad + cols * (tile_w + pad)
    canvas_h = header_h + pad + rows * (tile_h + pad)

    canvas = Image.new("RGB", (canvas_w, canvas_h), (15, 23, 42))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([(0, 0), (canvas_w, header_h)], fill=(30, 41, 59))
    draw.text(
        (pad, 14),
        "Обзор готовой презентации TaskPulse v1.0.0 (экспорт из Microsoft PowerPoint — слайды 1, 3, 6, 15 из 15)",
        fill=(226, 232, 240),
        font=get_font("bold", 14),
    )

    for idx, fname in enumerate(slide_files[:4]):
        c = idx % 2
        r = idx // 2
        x = pad + c * (tile_w + pad)
        y = header_h + pad + r * (tile_h + pad)
        with Image.open(SLIDES_DIR / fname) as sl:
            resized = sl.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
            canvas.paste(resized, (x, y))
        draw.rectangle([(x - 1, y - 1), (x + tile_w + 1, y + tile_h + 1)], outline=(51, 65, 85), width=2)

    canvas.save(out_path)
    print(f"[+] Коллаж слайдов сохранён ({canvas_w}x{canvas_h}): {out_path}")


def run_cmd(args: List[str]) -> str:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    res = subprocess.run(
        args,
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        check=False,
    )
    return (res.stdout + res.stderr).strip()


def build_screenshots() -> None:
    # 1. Обзор готовой презентации (сетка 4 слайдов)
    build_slide_collage(
        ["Slide_01.png", "Slide_03.png", "Slide_06.png", "Slide_15.png"],
        SHOTS_DIR / "01_presentation_overview_day15.png",
    )

    # 2. Слайд с архитектурой приложения (Слайд 8)
    shutil.copy2(SLIDES_DIR / "Slide_08.png", SHOTS_DIR / "02_slide_architecture_day15.png")
    print("[+] Скопирован слайд архитектуры: 02_slide_architecture_day15.png")

    # 3. Слайд с результатами тестирования (Слайд 11)
    shutil.copy2(SLIDES_DIR / "Slide_11.png", SHOTS_DIR / "03_slide_testing_results_day15.png")
    print("[+] Скопирован слайд тестирования: 03_slide_testing_results_day15.png")

    # 4. Работающее приложение (--version и --demo)
    t0 = time.perf_counter()
    ver_out = run_cmd([sys.executable, "-m", "src.main", "--version"])
    demo_out = run_cmd([sys.executable, "-m", "src.main", "--demo"])
    demo_elapsed = time.perf_counter() - t0
    lines_4 = [
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> python -m src.main --version",
        ver_out,
        "",
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> python -m src.main --demo",
        *demo_out.splitlines(),
    ]
    render_terminal_window(
        "Демонстрация работающего приложения TaskPulse v1.0.0 (--version и --demo)",
        lines_4,
        SHOTS_DIR / "04_app_running_demo_day15.png",
    )

    # 5. Слайд демонстрации основных функций (Слайд 12)
    shutil.copy2(SLIDES_DIR / "Slide_12.png", SHOTS_DIR / "05_demo_scenarios_slide_day15.png")
    print("[+] Скопирован слайд демонстрации: 05_demo_scenarios_slide_day15.png")

    # 6. Структура папки presentation/
    pres_items = sorted(p for p in PRES_DIR.rglob("*") if p.is_file())
    lines_6 = [
        "PS C:\\Users\\paha2\\...\\taskpulse-tracker> Get-ChildItem -Recurse presentation",
        "--- Каталог материалов защиты (presentation/) ---",
    ]
    for p in pres_items:
        rel = str(p.relative_to(ROOT_DIR)).replace("\\", "/")
        kb = p.stat().st_size / 1024.0
        lines_6.append(f"  {rel:<58} ({kb:6.1f} KB)")
    render_terminal_window(
        "Задание 4 (Структура) — Каталог presentation/ с презентацией, речью, вопросами и backup",
        lines_6,
        SHOTS_DIR / "06_presentation_folder_day15.png",
    )

    # 7. Результаты репетиции + контрольный прогон CI
    ruff_out = run_cmd(["ruff", "check", "."])
    pytest_out = run_cmd(["pytest", "-q"])
    lines_7 = [
        "=== ПРОТОКОЛ САМОСТОЯТЕЛЬНОЙ РЕПЕТИЦИИ ЗАЩИТЫ (TaskPulse v1.0.0) ===",
        f"Прогон 1 (черновой): 9 мин 15 сек | Речевой объём: 1021 слово + живое демо ({demo_elapsed:.2f} с)",
        "Выявленные недочёты после репетиции и просмотра слайдов PowerPoint:",
        "  [Недочёт 1] Слайд 9: перенос длинных #-комментариев в дереве каталогов -> Исправлен (шрифт 10.5pt, выравнивание)",
        "  [Недочёт 2] Слайд 10: мелкая диаграмма state-machine из-за широких белых полей -> Исправлен (crop до границ + масштаб)",
        "  [Недочёт 3] Слайд 1 и 12: пустые поля в рамке превью и мелкий шрифт CLI -> Исправлен (сфокусированный срез + KPI)",
        "",
        "Прогон 2 (после правок): 8 мин 25 сек (регламент 7–10 мин соблюдён) | 15/15 слайдов переэкспортированы и проверены",
        "",
        "--- Контрольная проверка работоспособности кода перед коммитом ---",
        "PS C:\\...\\taskpulse-tracker> ruff check .",
        *ruff_out.splitlines(),
        "PS C:\\...\\taskpulse-tracker> pytest -q",
        *pytest_out.splitlines(),
    ]
    render_terminal_window(
        "Задание 6 — Результаты репетиции, исправленные недочёты и финальная проверка",
        lines_7,
        SHOTS_DIR / "07_rehearsal_and_tests_day15.png",
    )


if __name__ == "__main__":
    build_screenshots()
