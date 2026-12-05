"""
Генератор брендированной графики для главной страницы GitHub TaskPulse:
1. docs/assets/taskpulse-hero.png           (1280x360) — Hero-баннер в README.md
2. docs/assets/taskpulse-social-preview.png (1280x640) — Обложка для GitHub Social Preview
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "docs" / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def get_font(style: str, size: int):
    font_map = {
        "bold": "segoeuib.ttf",
        "semibold": "seguisb.ttf",
        "regular": "segoeui.ttf",
        "mono": "consola.ttf",
        "monobold": "consolab.ttf",
    }
    try:
        return ImageFont.truetype(font_map.get(style, "segoeui.ttf"), size)
    except Exception:
        fallback = "arialbd.ttf" if "bold" in style else "arial.ttf"
        try:
            return ImageFont.truetype(fallback, size)
        except Exception:
            return ImageFont.load_default()


def draw_tech_grid(draw: ImageDraw.ImageDraw, width: int, height: int, step: int = 32) -> None:
    for x in range(0, width, step):
        draw.line([(x, 0), (x, height)], fill=(22, 33, 56), width=1)
    for y in range(0, height, step):
        draw.line([(0, y), (width, y)], fill=(22, 33, 56), width=1)

    # Мягкие радиальные свечения (упрощённые многослойные полупрозрачные круги через alpha-композицию)
    # Рисуются вызывающей стороной при необходимости


def apply_glow(base: Image.Image, center: tuple[int, int], radius: int, color: tuple[int, int, int]) -> Image.Image:
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    cx, cy = center
    steps = 18
    for i in range(steps, 0, -1):
        r = int(radius * (i / steps))
        alpha = int(28 * (1 - i / (steps + 1)))
        odraw.ellipse([(cx - r, cy - r), (cx + r, cy + r)], fill=(color[0], color[1], color[2], alpha))
    return Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")


def draw_mini_kanban_card(draw: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int) -> None:
    f_mono_sm = get_font("mono", 12)
    f_mono_b = get_font("monobold", 12)
    f_lbl = get_font("semibold", 12)

    draw.rounded_rectangle([(x0, y0), (x0 + w, y0 + h)], radius=12, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
    draw.rectangle([(x0 + 1, y0 + 1), (x0 + w - 1, y0 + 32)], fill=(30, 41, 59))
    draw.line([(x0, y0 + 32), (x0 + w, y0 + 32)], fill=(51, 65, 85), width=1)
    draw.ellipse([(x0 + 14, y0 + 11), (x0 + 23, y0 + 20)], fill=(239, 68, 68))
    draw.ellipse([(x0 + 29, y0 + 11), (x0 + 38, y0 + 20)], fill=(245, 158, 11))
    draw.ellipse([(x0 + 44, y0 + 11), (x0 + 53, y0 + 20)], fill=(16, 185, 129))
    draw.text((x0 + 68, y0 + 9), "taskpulse --board  [sprint-01]", fill=(148, 163, 184), font=f_mono_sm)

    cols = [
        ("TODO", (56, 189, 248), [("TP-102", "REST API", "6.0h"), ("TP-103", "CLI Hints", "3.5h")]),
        ("IN PROGRESS", (245, 158, 11), [("TP-101", "PBKDF2 Auth", "WIP 1/3")]),
        ("DONE", (16, 185, 129), [("TP-099", "Metrics CI", "100%"), ("TP-098", "Ruff Lint", "0 err")]),
    ]
    cw = (w - 40) // 3
    for idx, (cname, accent, items) in enumerate(cols):
        cx = x0 + 14 + idx * (cw + 6)
        cy = y0 + 44
        ch = h - 58
        draw.rounded_rectangle([(cx, cy), (cx + cw, cy + ch)], radius=8, fill=(20, 30, 50), outline=(42, 56, 82))
        draw.rounded_rectangle([(cx, cy), (cx + cw, cy + 4)], radius=2, fill=accent)
        draw.text((cx + 8, cy + 10), cname, fill=accent, font=f_mono_b)

        for j, (key, title, meta) in enumerate(items):
            iy = cy + 34 + j * 82
            draw.rounded_rectangle([(cx + 7, iy), (cx + cw - 7, iy + 72)], radius=6, fill=(30, 41, 59), outline=(51, 65, 85))
            draw.text((cx + 12, iy + 8), key, fill=(148, 163, 184), font=f_mono_sm)
            draw.text((cx + 12, iy + 26), title, fill=(241, 245, 249), font=f_lbl)
            draw.text((cx + 12, iy + 46), meta, fill=accent, font=f_mono_sm)


def build_hero_banner() -> None:
    width, height = 1280, 360
    img = Image.new("RGB", (width, height), (11, 17, 32))
    draw = ImageDraw.Draw(img)
    draw_tech_grid(draw, width, height, step=32)

    img = apply_glow(img, (200, 90), 280, (56, 189, 248))
    img = apply_glow(img, (1080, 260), 260, (16, 185, 129))
    draw = ImageDraw.Draw(img)

    # Левая вертикальная акцентная линия
    draw.rectangle([(0, 0), (6, height)], fill=(56, 189, 248))
    draw.rectangle([(0, height // 2), (6, height)], fill=(16, 185, 129))

    f_pill = get_font("monobold", 13)
    f_h1 = get_font("bold", 54)
    f_h1_sub = get_font("semibold", 30)
    f_desc = get_font("regular", 18)
    f_stat_val = get_font("monobold", 18)
    f_stat_lbl = get_font("regular", 12)

    # Верхний pill-бейдж с авто-подгонкой ширины
    pill_text = "v1.0.0  •  PYTHON 3.12+  •  CLEAN ARCHITECTURE  •  FACADE + DI"
    pb = draw.textbbox((0, 0), pill_text, font=f_pill)
    pill_w = (pb[2] - pb[0]) + 32
    draw.rounded_rectangle([(48, 34), (48 + pill_w, 62)], radius=14, fill=(22, 36, 60), outline=(56, 189, 248), width=1)
    draw.text((64, 41), pill_text, fill=(125, 211, 252), font=f_pill)

    # Заголовок и описание
    draw.text((48, 76), "TaskPulse", fill=(248, 250, 252), font=f_h1)
    draw.text((314, 98), "Issue Tracker & Kanban", fill=(56, 189, 248), font=f_h1_sub)
    draw.text(
        (48, 152),
        "Легковесная система управления задачами, WIP-лимитами и Burndown-аналитикой",
        fill=(148, 163, 184),
        font=f_desc,
    )

    # 4 карточки реальных метрик качества (подтверждённые на Дне 12)
    stats = [
        ("77 / 77", "100% Test Pass Rate", (16, 185, 129)),
        ("96.0%", "Branch Coverage", (56, 189, 248)),
        ("0 ERRORS", "Ruff Strict CI Gate", (129, 140, 248)),
        ("8.4 ms • 125 KB", "100 Tasks & Peak RAM", (245, 158, 11)),
    ]
    sx = 48
    sy = 216
    card_w = 184
    card_h = 96
    for i, (val, lbl, accent) in enumerate(stats):
        cx = sx + i * (card_w + 13)
        draw.rounded_rectangle([(cx, sy), (cx + card_w, sy + card_h)], radius=10, fill=(18, 28, 48), outline=(51, 65, 85))
        draw.rectangle([(cx + 12, sy), (cx + card_w - 12, sy + 3)], fill=accent)
        draw.text((cx + 15, sy + 22), val, fill=(248, 250, 252), font=f_stat_val)
        draw.text((cx + 15, sy + 56), lbl, fill=(148, 163, 184), font=f_stat_lbl)

    # Мини-окно Kanban справа
    draw_mini_kanban_card(draw, 848, 42, 388, 270)

    out_path = ASSETS_DIR / "taskpulse-hero.png"
    img.save(out_path)
    print(f"[+] Сохранено ({width}x{height}): {out_path}")


def build_social_preview() -> None:
    width, height = 1280, 640
    img = Image.new("RGB", (width, height), (11, 17, 32))
    draw = ImageDraw.Draw(img)
    draw_tech_grid(draw, width, height, step=40)

    img = apply_glow(img, (260, 150), 380, (56, 189, 248))
    img = apply_glow(img, (1020, 480), 340, (16, 185, 129))
    draw = ImageDraw.Draw(img)

    # Внутренняя безопасная рамка
    draw.rounded_rectangle([(32, 32), (width - 32, height - 32)], radius=20, fill=None, outline=(36, 50, 78), width=2)

    f_pill = get_font("monobold", 15)
    f_h1 = get_font("bold", 72)
    f_sub = get_font("semibold", 30)
    f_desc = get_font("regular", 21)
    f_card_t = get_font("bold", 20)
    f_card_b = get_font("regular", 15)
    f_foot = get_font("monobold", 16)

    sp_pill = "PYTHON 3.12+  •  CLEAN ARCHITECTURE  •  MIT"
    spb = draw.textbbox((0, 0), sp_pill, font=f_pill)
    draw.rounded_rectangle([(72, 68), (72 + (spb[2] - spb[0]) + 40, 102)], radius=17, fill=(22, 36, 60), outline=(56, 189, 248))
    draw.text((92, 76), sp_pill, fill=(125, 211, 252), font=f_pill)

    draw.text((72, 124), "TaskPulse", fill=(248, 250, 252), font=f_h1)
    draw.text((435, 154), "Issue Tracker & Kanban", fill=(56, 189, 248), font=f_sub)
    draw.text(
        (72, 224),
        "Лёгкий модульный трекер задач для командной разработки: PBKDF2-безопасность,\nстрогие WIP-лимиты Kanban, списание трудозатрат и Burndown-аналитика.",
        fill=(148, 163, 184),
        font=f_desc,
    )

    # 3 архитектурные карточки
    modules = [
        ("Auth & RBAC Security", "PBKDF2-HMAC-SHA256 (100k),\nсессионные токены и роли\nAdmin / Lead / Dev / Observer", (56, 189, 248)),
        ("Kanban & WIP Engine", "Frozen dataclass сущности,\nматрица статусных переходов,\nжёсткий контроль WIP-лимитов", (16, 185, 129)),
        ("Worklogs & Burndown", "Учёт времени в минутах,\nлинейный расчёт закрытия\nскоупа и остатка спринта", (245, 158, 11)),
    ]
    cw = 356
    ch = 160
    cy = 324
    for i, (title, body, accent) in enumerate(modules):
        cx = 72 + i * (cw + 34)
        draw.rounded_rectangle([(cx, cy), (cx + cw, cy + ch)], radius=14, fill=(18, 28, 48), outline=(51, 65, 85), width=2)
        draw.rectangle([(cx + 18, cy), (cx + cw - 18, cy + 4)], fill=accent)
        draw.text((cx + 22, cy + 20), title, fill=(248, 250, 252), font=f_card_t)
        draw.text((cx + 22, cy + 56), body, fill=(148, 163, 184), font=f_card_b)

    # Нижняя плашка качества
    draw.rounded_rectangle([(72, 518), (width - 72, 578)], radius=12, fill=(16, 26, 44), outline=(30, 64, 58), width=2)
    draw.text(
        (98, 538),
        "77/77 TESTS PASSED   |   96.0% BRANCH COVERAGE   |   RUFF 0 ERRORS   |   PEAK RAM 125 KB   |   CI ACTIVE",
        fill=(52, 211, 153),
        font=f_foot,
    )

    out_path = ASSETS_DIR / "taskpulse-social-preview.png"
    img.save(out_path)
    print(f"[+] Сохранено ({width}x{height}): {out_path}")


def main() -> None:
    build_hero_banner()
    build_social_preview()


if __name__ == "__main__":
    main()
