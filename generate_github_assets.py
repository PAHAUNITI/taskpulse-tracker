"""
Генератор минималистичной брендированной графики для GitHub TaskPulse
в эстетике матового студийного монохрома (референс: VISIOO / pixelstudio):
1. docs/assets/taskpulse-hero.png           (1280x420) — минималистичный Hero-баннер в README
2. docs/assets/taskpulse-social-preview.png (1280x640) — обложка для GitHub Social Preview
"""

import math
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "docs" / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def get_font(style: str, size: int):
    font_map = {
        "gothic_bold": "GOTHICB.TTF",
        "gothic": "GOTHIC.TTF",
        "segoe_semi": "seguisb.ttf",
        "segoe_bold": "segoeuib.ttf",
        "segoe": "segoeui.ttf",
    }
    try:
        return ImageFont.truetype(font_map.get(style, "GOTHIC.TTF"), size)
    except Exception:
        fallback = "arialbd.ttf" if "bold" in style else "arial.ttf"
        try:
            return ImageFont.truetype(fallback, size)
        except Exception:
            return ImageFont.load_default()


def build_matte_grain_bg(width: int, height: int) -> Image.Image:
    """Создает плавный студийный темно-графитовый градиент с деликатным пленочным зерном."""
    # Генерируем гладкую карту освещения в низком разрешении и апскейлим бикубически (0 бандинга)
    lw, lh = 160, 90
    light_map = Image.new("RGB", (lw, lh))
    px = light_map.load()

    for y in range(lh):
        ny = y / (lh - 1)
        for x in range(lw):
            nx = x / (lw - 1)
            # Мягкий источник света сверху по центру + легкая виньетка к низу и краям
            dx = (nx - 0.5) * 1.15
            dy = (ny - 0.08) * 1.05
            dist = math.sqrt(dx * dx + dy * dy)
            glow = max(0.0, 1.0 - dist * 0.92) ** 1.7
            # Базовый тон от #111112 по углам до #2E2E30 в зоне верхнего света
            v = int(17 + 29 * glow)
            px[x, y] = (v, v, min(255, v + 2))

    bg = light_map.resize((width, height), Image.Resampling.BICUBIC)

    # Тонкая монохромная зернистость (film grain) поверх матового фона
    noise_gray = Image.effect_noise((width, height), 7.5)
    noise_rgb = Image.merge("RGB", (noise_gray, noise_gray, noise_gray))
    # Мягкое смешивание, чтобы шум ощущался как бумага/анодированный металл, без пестроты
    bg = ImageChops.add_modulo(
        bg,
        Image.new("RGB", (width, height), (0, 0, 0)),
    )
    return Image.blend(bg, ImageChops.soft_light(bg, noise_rgb), 0.38)


def draw_tracked_text_centered(
    draw: ImageDraw.ImageDraw,
    center_x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int] | tuple[int, int, int, int],
    tracking: int = 0,
) -> tuple[int, int, int, int]:
    """Рисует текст с заданным межбуквенным интервалом (tracking) строго по центру center_x."""
    widths = []
    for ch in text:
        bbox = draw.textbbox((0, 0), ch, font=font)
        widths.append(bbox[2] - bbox[0])
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    start_x = int(center_x - total_w / 2)
    cur_x = start_x
    for i, ch in enumerate(text):
        draw.text((cur_x, y), ch, font=font, fill=fill)
        cur_x += widths[i] + tracking
    return start_x, y, start_x + total_w, y


def draw_wordmark_with_silver_fade(
    canvas: Image.Image,
    center_x: int,
    center_y: int,
    font_size: int,
    tag_size: int,
) -> None:
    """Рисует центральный логотип TASKPULSE с переходом правой части в серебристый градиент + 'v1'."""
    f_main = get_font("gothic_bold", font_size)
    f_tag = get_font("gothic_bold", tag_size)

    word = "TASKPULSE"
    tracking = max(1, int(font_size * 0.035))

    # Расчёт точной геометрии слова в 1-канальной маске
    mask_canvas = Image.new("L", canvas.size, 0)
    mdraw = ImageDraw.Draw(mask_canvas)

    char_advances = []
    for ch in word:
        adv = mdraw.textlength(ch, font=f_main)
        char_advances.append(adv)

    total_w = sum(char_advances) + tracking * (len(word) - 1)
    start_x = center_x - total_w / 2.0

    # Определяем реальный вертикальный бокс шрифта для идеального центрирования по y
    sample_bbox = mdraw.textbbox((0, 0), word, font=f_main)
    text_h = sample_bbox[3] - sample_bbox[1]
    top_y = int(center_y - text_h / 2 - sample_bbox[1])

    cur_x = start_x
    for ch, adv in zip(word, char_advances):
        mdraw.text((cur_x, top_y), ch, font=f_main, fill=255)
        cur_x += adv + tracking

    # Добавляем аккуратную микро-метку "v1" сверху справа (в духе "TM" в референсе)
    tag_text = "TM"
    tag_x = int(start_x + total_w + font_size * 0.04)
    tag_y = int(top_y + sample_bbox[1] - tag_size * 0.12)
    mdraw.text((tag_x, tag_y), tag_text, font=f_tag, fill=255)

    # Горизонтальный градиент заливки: TASK — плотно-белый, PULSE — плавно в матовый серебристо-серый
    grad = Image.new("RGB", canvas.size, (244, 244, 246))
    g_strip = Image.new("RGB", (canvas.width, 1))
    gpx = g_strip.load()

    fade_start_x = int(start_x + total_w * 0.42)
    fade_end_x = int(start_x + total_w * 1.02)
    for x in range(canvas.width):
        if x <= fade_start_x:
            c = 244
        elif x >= fade_end_x:
            c = 154
        else:
            t = (x - fade_start_x) / max(1, fade_end_x - fade_start_x)
            # Плавная кубическая кривая перехода
            t_smooth = t * t * (3 - 2 * t)
            c = int(244 - (244 - 154) * t_smooth)
        gpx[x, 0] = (c, c, min(255, c + 2))
    grad = g_strip.resize(canvas.size, Image.Resampling.NEAREST)

    canvas.paste(grad, (0, 0), mask_canvas)


def draw_top_studio_mark(draw: ImageDraw.ImageDraw, center_x: int, y: int, scale: float = 1.0) -> None:
    """Рисует верхний минимальный штамп: 'pahauniti  [эмблема]  taskpulse'."""
    f_top = get_font("gothic", int(16 * scale))
    color_txt = (132, 132, 138)
    color_icon = (122, 122, 128)

    left_txt = "pahauniti"
    right_txt = "taskpulse"

    w_left = draw.textlength(left_txt, font=f_top)
    bbox = draw.textbbox((0, 0), left_txt, font=f_top)
    th = bbox[3] - bbox[1]

    icon_sz = int(16 * scale)
    gap = int(12 * scale)
    ix = int(center_x - icon_sz / 2)
    iy = int(y + bbox[1] + (th - icon_sz) / 2 + 1)

    # Геометрическая микро-эмблема (две смещенные рамки Kanban — чисто, без деталей)
    stroke = max(1, int(2 * scale))
    s_small = int(icon_sz * 0.72)
    draw.rectangle([(ix, iy), (ix + s_small, iy + s_small)], outline=color_icon, width=stroke)
    draw.rectangle(
        [(ix + icon_sz - s_small, iy + icon_sz - s_small), (ix + icon_sz, iy + icon_sz)],
        outline=color_icon,
        width=stroke,
    )

    draw.text((int(ix - gap - w_left), y), left_txt, font=f_top, fill=color_txt)
    draw.text((int(ix + icon_sz + gap), y), right_txt, font=f_top, fill=color_txt)


def draw_bottom_tagline(draw: ImageDraw.ImageDraw, center_x: int, y: int, scale: float = 1.0) -> None:
    """Рисует нижнюю подпись с тонкими горизонтальными линиями по краям."""
    f_bot = get_font("gothic_bold", int(15 * scale))
    text = "issue tracker & kanban"
    tracking = max(1, int(1.2 * scale))

    widths = [draw.textbbox((0, 0), ch, font=f_bot)[2] - draw.textbbox((0, 0), ch, font=f_bot)[0] for ch in text]
    total_w = sum(widths) + tracking * (len(text) - 1)
    tb = draw.textbbox((0, 0), text, font=f_bot)
    th = tb[3] - tb[1]

    start_x, _, end_x, _ = draw_tracked_text_centered(
        draw, center_x, y, text, f_bot, (226, 226, 230), tracking=tracking
    )

    line_y = int(y + tb[1] + th / 2 + 1)
    line_len = int(46 * scale)
    gap = int(16 * scale)
    line_color = (158, 158, 164)
    lw = max(1, int(1.2 * scale))

    draw.line([(start_x - gap - line_len, line_y), (start_x - gap, line_y)], fill=line_color, width=lw)
    draw.line([(end_x + gap, line_y), (end_x + gap + line_len, line_y)], fill=line_color, width=lw)


def render_minimal_banner(width: int, height: int, out_path: Path) -> None:
    scale = 1.0 if height <= 450 else 1.25
    canvas = build_matte_grain_bg(width, height)
    draw = ImageDraw.Draw(canvas)

    draw_top_studio_mark(draw, width // 2, int(height * 0.085), scale=scale)
    draw_wordmark_with_silver_fade(
        canvas,
        center_x=width // 2,
        center_y=int(height * 0.50),
        font_size=int(92 * scale),
        tag_size=int(18 * scale),
    )
    draw = ImageDraw.Draw(canvas)
    draw_bottom_tagline(draw, width // 2, int(height * 0.865), scale=scale)

    canvas.save(out_path, optimize=True)
    print(f"[+] Сохранено ({width}x{height}): {out_path}")


def main() -> None:
    render_minimal_banner(1280, 420, ASSETS_DIR / "taskpulse-hero.png")
    render_minimal_banner(1280, 640, ASSETS_DIR / "taskpulse-social-preview.png")


if __name__ == "__main__":
    main()
