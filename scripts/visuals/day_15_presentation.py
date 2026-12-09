"""
Генератор презентации для защиты проекта «TaskPulse v1.0.0» (День 15):
Создаёт presentation/Project_Presentation.pptx (15 слайдов 16:9 в едином студийном стиле).
"""

from pathlib import Path
from typing import Iterable, Tuple

from PIL import Image, ImageChops
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parents[2]
PRES_DIR = ROOT_DIR / "presentation"
PRES_DIR.mkdir(parents=True, exist_ok=True)
OUT_PPTX = PRES_DIR / "Project_Presentation.pptx"

# Студийная цветовая палитра (TaskPulse Dark Studio)
BG_DARK = RGBColor(9, 13, 22)        # #090D16
CARD_BG = RGBColor(17, 24, 39)       # #111827
CARD_ALT = RGBColor(23, 33, 52)      # #172134
BORDER_SUB = RGBColor(51, 65, 85)    # #334155
LIGHT_FRAME = RGBColor(248, 250, 252)  # #F8FAFC под светлые диаграммы

TEXT_MAIN = RGBColor(248, 250, 252)  # #F8FAFC
TEXT_MUTED = RGBColor(148, 163, 184) # #94A3B8
TEXT_SOFT = RGBColor(203, 213, 225)  # #CBD5E1

ACCENT_BLUE = RGBColor(56, 189, 248) # #38BDF8
ACCENT_GREEN = RGBColor(16, 185, 129)# #10B981
ACCENT_AMBER = RGBColor(245, 158, 11)# #F59E0B
ACCENT_RED = RGBColor(248, 113, 113) # #F87171
ACCENT_INDIGO = RGBColor(129, 140, 248) # #818CF8

FONT_FAMILY = "Segoe UI"
FONT_MONO = "Consolas"
TOTAL_SLIDES = 15


def set_slide_bg(slide, color: RGBColor = BG_DARK) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor = CARD_BG,
    border_color: RGBColor | None = BORDER_SUB,
    border_pt: float = 1.0,
    rounded: bool = True,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if rounded and shape.adjustments:
        shape.adjustments[0] = 0.04
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    return shape


def add_text_box(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    *,
    size: int = 14,
    color: RGBColor = TEXT_MAIN,
    bold: bool = False,
    font_name: str = FONT_FAMILY,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return box


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: Iterable[Tuple[str, str]],
    *,
    size: int = 14,
    space_after: int = 8,
    accent: RGBColor = ACCENT_BLUE,
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.2
        r_dot = p.add_run()
        r_dot.text = "▸ "
        r_dot.font.name = FONT_FAMILY
        r_dot.font.size = Pt(size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = accent

        if lead:
            r_lead = p.add_run()
            r_lead.text = lead + " "
            r_lead.font.name = FONT_FAMILY
            r_lead.font.size = Pt(size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = TEXT_MAIN

        if body:
            r_body = p.add_run()
            r_body.text = body
            r_body.font.name = FONT_FAMILY
            r_body.font.size = Pt(size)
            r_body.font.color.rgb = TEXT_SOFT
    return box


def add_header_and_footer(
    slide, slide_num: int, section_tag: str, title: str, subtitle: str
) -> None:
    set_slide_bg(slide, BG_DARK)
    # Верхняя тонкая акцентная линия
    add_rect(slide, 0.0, 0.0, 13.333, 0.06, fill_color=ACCENT_BLUE, border_color=None, rounded=False)

    # Категорийный тег
    add_text_box(
        slide, 0.65, 0.28, 9.0, 0.3,
        section_tag.upper(),
        size=10, color=ACCENT_BLUE, bold=True,
    )
    # Главный заголовок
    add_text_box(
        slide, 0.65, 0.56, 12.0, 0.55,
        title,
        size=25, color=TEXT_MAIN, bold=True,
    )
    # Подзаголовок
    add_text_box(
        slide, 0.65, 1.10, 12.0, 0.35,
        subtitle,
        size=13, color=TEXT_MUTED,
    )
    # Разделитель
    add_rect(slide, 0.65, 1.50, 12.03, 0.015, fill_color=BORDER_SUB, border_color=None, rounded=False)

    # Нижний колонтитул
    add_rect(slide, 0.65, 7.05, 12.03, 0.015, fill_color=BORDER_SUB, border_color=None, rounded=False)
    add_text_box(
        slide, 0.65, 7.10, 9.0, 0.3,
        "TaskPulse v1.0.0  ·  Issue Tracker & Kanban  ·  Коновалов П.С. (ИСП 431)",
        size=10, color=TEXT_MUTED,
    )
    add_text_box(
        slide, 10.68, 7.10, 2.0, 0.3,
        f"{slide_num:02d} / {TOTAL_SLIDES}",
        size=10, color=ACCENT_BLUE, bold=True, align=PP_ALIGN.RIGHT,
    )


def crop_uniform_margins(src_path: Path, out_name: str, pad: int = 24) -> Path:
    """Обрезает избыточные однотонные поля по краям диаграммы/скриншота во временный файл."""
    scratch_dir = Path(
        r"C:\Users\paha2\.gemini\antigravity\brain\7e29f4f9-9c77-4feb-884d-9f92407d0245\scratch"
    )
    scratch_dir.mkdir(parents=True, exist_ok=True)
    out_path = scratch_dir / out_name
    with Image.open(src_path) as im:
        rgb = im.convert("RGB")
        bg = Image.new("RGB", rgb.size, rgb.getpixel((0, 0)))
        diff = ImageChops.difference(rgb, bg)
        bbox = diff.getbbox()
        if not bbox:
            rgb.save(out_path)
            return out_path
        x0 = max(0, bbox[0] - pad)
        y0 = max(0, bbox[1] - pad)
        x1 = min(rgb.width, bbox[2] + pad)
        y1 = min(rgb.height, bbox[3] + pad)
        rgb.crop((x0, y0, x1, y1)).save(out_path)
    return out_path


def crop_vertical_slice(src_path: Path, out_name: str, y_start_ratio: float, y_end_ratio: float) -> Path:
    """Вырезает сфокусированный фрагмент длинного консольного скриншота без уменьшения шрифта."""
    scratch_dir = Path(
        r"C:\Users\paha2\.gemini\antigravity\brain\7e29f4f9-9c77-4feb-884d-9f92407d0245\scratch"
    )
    scratch_dir.mkdir(parents=True, exist_ok=True)
    out_path = scratch_dir / out_name
    with Image.open(src_path) as im:
        y0 = int(im.height * y_start_ratio)
        y1 = int(im.height * y_end_ratio)
        im.crop((0, y0, im.width, y1)).save(out_path)
    return out_path


def add_fitted_image(
    slide,
    img_path: Path,
    left: float,
    top: float,
    max_w: float,
    max_h: float,
    light_backdrop: bool = False,
) -> None:
    if not img_path.exists():
        raise FileNotFoundError(f"Изображение для слайда не найдено: {img_path}")
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih

    pad = 0.14 if light_backdrop else 0.04
    avail_w = max_w - 2 * pad
    avail_h = max_h - 2 * pad

    if avail_w / avail_h > ratio:
        draw_h = avail_h
        draw_w = draw_h * ratio
    else:
        draw_w = avail_w
        draw_h = draw_w / ratio

    cx = left + (max_w - draw_w) / 2
    cy = top + (max_h - draw_h) / 2

    frame_color = LIGHT_FRAME if light_backdrop else CARD_BG
    add_rect(slide, left, top, max_w, max_h, fill_color=frame_color, border_color=BORDER_SUB, border_pt=1.0)
    slide.shapes.add_picture(str(img_path), Inches(cx), Inches(cy), width=Inches(draw_w), height=Inches(draw_h))


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    body_items: Iterable[Tuple[str, str]],
    *,
    accent: RGBColor = ACCENT_BLUE,
    title_size: int = 15,
    body_size: int = 13,
):
    add_rect(slide, left, top, width, height, fill_color=CARD_BG, border_color=BORDER_SUB, border_pt=1.0)
    add_rect(slide, left + 0.04, top + 0.04, width - 0.08, 0.055, fill_color=accent, border_color=None, rounded=False)
    add_text_box(slide, left + 0.18, top + 0.18, width - 0.36, 0.4, title, size=title_size, color=TEXT_MAIN, bold=True)
    add_bullets(slide, left + 0.18, top + 0.62, width - 0.36, height - 0.72, body_items, size=body_size, accent=accent)


def build_presentation() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ---------- СЛАЙД 1. Титульный слайд ----------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG_DARK)
    add_rect(s1, 0.0, 0.0, 13.333, 0.08, fill_color=ACCENT_BLUE, border_color=None, rounded=False)

    # Бейдж версии и практики
    add_rect(s1, 0.75, 0.75, 6.2, 0.42, fill_color=CARD_ALT, border_color=ACCENT_BLUE, border_pt=1.0)
    add_text_box(
        s1, 0.85, 0.79, 6.0, 0.34,
        "РЕЛИЗ v1.0.0  ·  ПРОИЗВОДСТВЕННАЯ ПРАКТИКА  ·  09.02.07",
        size=11, color=ACCENT_BLUE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
    )

    add_text_box(
        s1, 0.75, 1.45, 7.6, 0.9,
        "TaskPulse",
        size=46, color=TEXT_MAIN, bold=True,
    )
    add_text_box(
        s1, 0.75, 2.30, 7.8, 1.1,
        "Система контроля, распределения задач и аналитики спринтов\n(Lightweight Issue Tracker & Kanban Platform)",
        size=20, color=ACCENT_BLUE, bold=True,
    )
    add_text_box(
        s1, 0.75, 3.45, 7.6, 0.85,
        "Модульное Python-ядро с ролевой моделью RBAC, контролем WIP-лимитов,\nучётом трудозатрат, расчётом Burndown и статической веб-витриной.",
        size=14, color=TEXT_SOFT,
    )

    # Карточка метаданных внизу слева
    add_rect(s1, 0.75, 4.75, 7.5, 1.85, fill_color=CARD_BG, border_color=BORDER_SUB)
    add_text_box(
        s1, 1.0, 4.92, 7.0, 1.5,
        "Выполнил:  студент группы ИСП 431 Коновалов П. С.\n"
        "Руководитель:  преподаватель Роман Владимирович\n"
        "Репозиторий:  github.com/PAHAUNITI/taskpulse-tracker\n"
        "Год защиты:  2026 г.",
        size=13, color=TEXT_SOFT,
    )

    # Правая превью-панель со скриншотом Kanban-прототипа (без пустых вертикальных полей) + 3 мини-KPI
    add_fitted_image(
        s1,
        ROOT_DIR / "docs" / "testing" / "screenshots" / "06_github_pages_live_day13.png",
        8.45, 1.45, 4.28, 2.66,
        light_backdrop=False,
    )
    add_text_box(
        s1, 8.45, 4.14, 4.28, 0.28,
        "Веб-прототип Kanban-доски · GitHub Pages",
        size=10, color=TEXT_MUTED, align=PP_ALIGN.CENTER,
    )
    mini_kpis = [
        ("78 / 78", "автотестов (100% Pass)", ACCENT_GREEN),
        ("96.0%", "покрытие ветвлений", ACCENT_BLUE),
        ("0 ошибок", "Ruff CI & 8.42 мс", ACCENT_AMBER),
    ]
    my = 4.58
    for mv, ml, mc in mini_kpis:
        add_rect(s1, 8.45, my, 4.28, 0.58, fill_color=CARD_BG, border_color=mc, border_pt=1.0)
        add_text_box(s1, 8.6, my + 0.08, 1.35, 0.42, mv, size=14, color=mc, bold=True, valign=MSO_ANCHOR.MIDDLE)
        add_text_box(s1, 9.95, my + 0.08, 2.65, 0.42, ml, size=11.5, color=TEXT_SOFT, valign=MSO_ANCHOR.MIDDLE)
        my += 0.70

    # ---------- СЛАЙД 2. Актуальность проекта ----------
    s2 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s2, 2, "Контекст и предпосылки",
        "Актуальность проекта",
        "Почему малым командам разработки нужен специализированный облегчённый трекер",
    )
    add_card(
        s2, 0.65, 1.85, 3.8, 3.55,
        "1. Дефицит прозрачности",
        [
            ("Разрозненные каналы:", "задачи теряются в мессенджерах и текстовых списках."),
            ("Слепая нагрузка:", "тимлид не видит перегрузку разработчиков в реальном времени."),
            ("Нет метрик:", "отсутствует быстрый расчёт остатка трудоёмкости спринта."),
        ],
        accent=ACCENT_BLUE,
    )
    add_card(
        s2, 4.76, 1.85, 3.8, 3.55,
        "2. Барьер тяжеловесных ALM",
        [
            ("Избыточность Jira:", "десятки обязательных настроек и полей для команды из 5 человек."),
            ("Высокий порог входа:", "долгое обучение участников и сложная инфраструктура."),
            ("Ресурсоёмкость:", "потребность в мощном сервере даже для локального трекинга."),
        ],
        accent=ACCENT_AMBER,
    )
    add_card(
        s2, 8.88, 1.85, 3.8, 3.55,
        "3. Запрос на скорость и WIP",
        [
            ("Контроль потока:", "жёсткие WIP-лимиты снижают переключение контекста."),
            ("Безопасность из коробки:", "RBAC-разграничение и защита паролей PBKDF2."),
            ("Готовность к развитию:", "чистый контракт ядра облегчает перенос на Web API."),
        ],
        accent=ACCENT_GREEN,
    )
    add_rect(s2, 0.65, 5.65, 12.03, 1.1, fill_color=CARD_ALT, border_color=ACCENT_BLUE)
    add_text_box(
        s2, 0.9, 5.82, 11.5, 0.78,
        "Ключевой тезис:  малые команды (3–10 разработчиков) и учебные проектные группы нуждаются в лёгком инструменте "
        "класса Kanban + Time Tracking, который запускается за секунды, контролирует дисциплину статусов и сразу даёт Burndown-аналитику.",
        size=13.5, color=TEXT_MAIN, valign=MSO_ANCHOR.MIDDLE,
    )

    # ---------- СЛАЙД 3. Проблема и её решение ----------
    s3 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s3, 3, "Проблематика",
        "Проблема и предлагаемое решение",
        "Сопоставление выявленных проблем процесса разработки с инженерными механизмами TaskPulse",
    )
    add_card(
        s3, 0.65, 1.85, 5.8, 4.9,
        "Выявленные проблемы",
        [
            ("Хаотичные переходы:", "разработчик закрывает тикет из бэклога, минуя код-ревью."),
            ("Переполнение 'В работе':", "одновременно открыто 7–10 задач, ни одна не доходит до релиза."),
            ("Искажение оценки:", "невозможно отследить списания часов и реальный остаток спринта."),
            ("Риски данных и прав:", "отсутствие изоляции ролей (наблюдатель меняет доску) и слабая валидация чисел (NaN/отрицательные)."),
        ],
        accent=ACCENT_RED, title_size=17, body_size=14,
    )
    add_card(
        s3, 6.88, 1.85, 5.8, 4.9,
        "Решение в TaskPulse v1.0.0",
        [
            ("Граф переходов:", "VALID_STATUS_TRANSITIONS жёстко задаёт маршрут BACKLOG -> TODO -> IN_PROGRESS -> CODE_REVIEW -> DONE."),
            ("Контроль WIP-лимитов:", "по умолчанию 3 задачи в работе и 2 на ревью; превышение блокируется с кодом WIP_LIMIT_EXCEEDED."),
            ("Worklog + Burndown:", "списание 1–1440 мин мгновенно пересчитывает остаток часов и процент выработки."),
            ("Безопасность и контракты:", "PBKDF2-HMAC-SHA256 (100k итераций), 4 роли RBAC, иммутабельные модели и маскировка логов."),
        ],
        accent=ACCENT_GREEN, title_size=17, body_size=14,
    )

    # ---------- СЛАЙД 4. Цель и задачи ----------
    s4 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s4, 4, "Постановка задачи",
        "Цель и задачи разработки",
        "От формализации требований и архитектуры к проверенному релизу v1.0.0",
    )
    add_rect(s4, 0.65, 1.82, 12.03, 1.08, fill_color=CARD_ALT, border_color=ACCENT_GREEN)
    add_text_box(
        s4, 0.9, 1.92, 11.5, 0.88,
        "Цель проекта:  спроектировать, реализовать и верифицировать программный комплекс «TaskPulse» "
        "для управления задачами по методологии Kanban, учёта трудозатрат и расчёта аналитики спринта с промышленным уровнем надёжности.",
        size=15, color=TEXT_MAIN, bold=True, valign=MSO_ANCHOR.MIDDLE,
    )
    tasks_data = [
        ("01. Анализ и проектирование", "Собрать требования FR-01..FR-12 и NFR-01..NFR-10, построить 10 архитектурных диаграмм (UML, IDEF0, DFD).", ACCENT_BLUE),
        ("02. Доменное ядро и безопасность", "Реализовать иммутабельные сущности, иерархию DomainError, PBKDF2-аутентификацию и матрицу RBAC.", ACCENT_GREEN),
        ("03. Kanban-движок и аналитика", "Разработать контроль переходов и WIP-лимитов, фильтр задач, Worklog и расчёт Burndown-отчёта.", ACCENT_INDIGO),
        ("04. Качество, тесты и CI", "Достичь высокого покрытия автотестами pytest-cov, очистить код линтером Ruff и подключить GitHub Actions.", ACCENT_AMBER),
        ("05. Релиз и документация", "Выпустить релиз v1.0.0 по Git Flow, опубликовать веб-витрину на GitHub Pages и комплект руководств.", ACCENT_BLUE),
    ]
    y = 3.12
    for idx, (head, desc, col) in enumerate(tasks_data):
        add_rect(s4, 0.65, y, 12.03, 0.68, fill_color=CARD_BG, border_color=BORDER_SUB)
        add_rect(s4, 0.65, y, 0.1, 0.68, fill_color=col, border_color=None, rounded=False)
        add_text_box(s4, 0.92, y + 0.12, 3.6, 0.44, head, size=14, color=TEXT_MAIN, bold=True)
        add_text_box(s4, 4.65, y + 0.12, 7.8, 0.44, desc, size=13, color=TEXT_SOFT)
        y += 0.77

    # ---------- СЛАЙД 5. Целевая аудитория ----------
    s5 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s5, 5, "Пользователи системы",
        "Целевая аудитория и ролевая модель (RBAC)",
        "Система рассчитана на команды разработки (3–10 чел.), студенческие команды и QA-отделы",
    )
    roles = [
        ("Administrator", "Полный контроль системы", [("Права:", "управление пользователями, конфигурация WIP и аудит."), ("Задача:", "первичная настройка среды и контроль логов.")], ACCENT_RED),
        ("Team Lead", "Управление спринтом", [("Права:", "назначение исполнителей, настройка WIP, аналитика."), ("Задача:", "балансировка загрузки команды и оценка скоупа.")], ACCENT_AMBER),
        ("Developer", "Исполнение задач", [("Права:", "создание тикетов, переводы статуса, Worklog."), ("Задача:", "ведение карточек до DONE и учёт часов.")], ACCENT_BLUE),
        ("Observer", "Безопасный мониторинг", [("Права:", "только чтение доски Kanban и метрик."), ("Задача:", "контроль прогресса заказчиком без риска правок.")], ACCENT_GREEN),
    ]
    positions = [(0.65, 1.85), (6.75, 1.85), (0.65, 3.85), (6.75, 3.85)]
    for (r_title, r_sub, r_items, r_col), (px, py) in zip(roles, positions):
        add_rect(s5, px, py, 5.93, 1.8, fill_color=CARD_BG, border_color=BORDER_SUB)
        add_rect(s5, px, py, 0.1, 1.8, fill_color=r_col, border_color=None, rounded=False)
        add_text_box(s5, px + 0.25, py + 0.12, 3.0, 0.38, r_title, size=17, color=TEXT_MAIN, bold=True)
        add_text_box(s5, px + 3.1, py + 0.16, 2.6, 0.34, r_sub, size=12, color=r_col, bold=True, align=PP_ALIGN.RIGHT)
        add_bullets(s5, px + 0.25, py + 0.56, 5.45, 1.15, r_items, size=13, space_after=4, accent=r_col)

    add_rect(s5, 0.65, 5.88, 12.03, 0.85, fill_color=CARD_ALT, border_color=BORDER_SUB)
    add_text_box(
        s5, 0.85, 6.0, 11.6, 0.6,
        "Входные требования к пользователю:  базовые навыки работы в командной строке (PowerShell/bash) и понимание жизненного цикла задачи Kanban.",
        size=13, color=TEXT_SOFT, valign=MSO_ANCHOR.MIDDLE,
    )

    # ---------- СЛАЙД 6. Функциональные возможности ----------
    s6 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s6, 6, "Функциональный охват (FR-01..FR-12)",
        "Функциональные возможности приложения",
        "Шесть ключевых модульных подсистем в текущей реализации v1.0.0",
    )
    feats = [
        ("Аутентификация и RBAC", [("PBKDF2:", "хэширование 100 000 итераций и соль."), ("Токены:", "TTL-сессии 24 часа и сверка secrets.compare_digest.")], ACCENT_BLUE),
        ("Регистрация тикетов", [("Ключи:", "автогенерация TP-101, TP-102... и приоритеты."), ("Валидация:", "защита от NaN, Inf, bool и пустых строк.")], ACCENT_GREEN),
        ("Kanban и WIP-лимиты", [("5 колонок:", "BACKLOG -> TODO -> IN_PROGRESS -> REVIEW -> DONE."), ("Ограничения:", "запрет неверных переходов и переполнения WIP.")], ACCENT_AMBER),
        ("Поиск и фильтрация", [("Линейный проход:", "фильтрация по статусу, приоритету, автору."), ("Сложность:", "снижена с V(G)=9 до 2 за счёт _matches_filter.")], ACCENT_INDIGO),
        ("Worklog и Burndown", [("Трудозатраты:", "списание 1–1440 мин, автопересчёт остатка."), ("Отчётность:", "процент скоупа и выработки трудозатрат.")], ACCENT_GREEN),
        ("CLI и Веб-витрина", [("Точка входа:", "режимы --version, --demo, --interactive с подсказками."), ("GitHub Pages:", "автономный интерактивный веб-прототип UI.")], ACCENT_BLUE),
    ]
    for i, (ft, fi, fc) in enumerate(feats):
        col_i = i % 3
        row_i = i // 3
        fx = 0.65 + col_i * 4.11
        fy = 1.85 + row_i * 2.5
        add_card(s6, fx, fy, 3.82, 2.25, ft, fi, accent=fc, title_size=15, body_size=12)

    # ---------- СЛАЙД 7. Используемые технологии ----------
    s7 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s7, 7, "Технологический стек",
        "Используемые технологии и инструменты",
        "Осознанный выбор stdlib-first ядра на Python 3.12 с минимальным риском зависимостей",
    )
    add_card(
        s7, 0.65, 1.85, 5.85, 4.9,
        "Ядро приложения и веб-демо",
        [
            ("Python 3.11 / 3.12:", "строгая типизация, dataclasses(frozen=True), enum."),
            ("0 runtime-зависимостей:", "hashlib, secrets, logging, argparse, uuid из stdlib."),
            ("Конфигурация:", "AppConfig с загрузкой env-переменных (settings.py)."),
            ("Веб-прототип:", "чистый HTML5, CSS3 и модульный ES6 JavaScript (ветка gh-pages, localStorage)."),
            ("Задел под сервер:", "FastAPI-каркас routes.py и docker-compose.yml (PostgreSQL 16)."),
        ],
        accent=ACCENT_BLUE, title_size=16, body_size=13,
    )
    add_card(
        s7, 6.83, 1.85, 5.85, 4.9,
        "Инженерия качества, CI и документация",
        [
            ("Pytest 9.2 + Cov 7.1:", "78 автотестов с контролем ветвлений (--cov-branch)."),
            ("Ruff Linter:", "контроль стиля, сложности Маккейба C901 и безопасности."),
            ("GitHub Actions CI:", "автопрогон тестов для main, develop и release/*."),
            ("Git Flow + SemVer:", "ветки feature/*, PR #2, ручной merge и тег v1.0.0."),
            ("Python-Docx / Pptx / PIL:", "автогенерация ГОСТ-отчётов и презентации."),
        ],
        accent=ACCENT_GREEN, title_size=16, body_size=13,
    )

    # ---------- СЛАЙД 8. Архитектура приложения ----------
    s8 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s8, 8, "Программная архитектура",
        "Архитектура программного продукта",
        "Clean Architecture + Contract-First + паттерн «Фасад и внедрение зависимостей»",
    )
    add_card(
        s8, 0.65, 1.80, 4.15, 5.0,
        "Ключевые слои",
        [
            ("Presentation:", "src/main.py — изолированный CLI и глобальный try/finally."),
            ("Facade & DI:", "TaskPulseApp (src/app.py) — оркестрация сервисов и сессий."),
            ("Vertical Modules:", "Auth, Tasks, TimeTracking со слабой связанностью."),
            ("Domain & Infra:", "неизменяемые контракты, DomainError и SensitiveDataFilter."),
        ],
        accent=ACCENT_BLUE, title_size=15, body_size=12,
    )
    add_fitted_image(
        s8,
        ROOT_DIR / "docs" / "diagrams" / "module_integration_architecture.png",
        5.05, 1.80, 7.63, 5.0,
        light_backdrop=True,
    )

    # ---------- СЛАЙД 9. Структура программного продукта ----------
    s9 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s9, 9, "Организация репозитория",
        "Структура программного продукта",
        "Прозрачное разделение кода, тестов, конфигурации, документации и материалов защиты",
    )
    add_rect(s9, 0.65, 1.82, 6.65, 4.95, fill_color=RGBColor(13, 19, 33), border_color=BORDER_SUB)
    tree_txt = (
        "taskpulse-tracker/\n"
        "├── src/\n"
        "│   ├── app.py              # Фасад TaskPulseApp + DI\n"
        "│   ├── main.py             # CLI (--version/--demo/--interactive)\n"
        "│   ├── domain/             # Контракты, валидаторы, DomainError\n"
        "│   ├── infrastructure/     # Логгер и маскировка секретов\n"
        "│   ├── modules/            # auth, tasks, time_tracking\n"
        "│   └── client/ & server/   # Задел TypeScript и FastAPI\n"
        "├── config/                 # AppConfig и .env.example\n"
        "├── tests/                  # 78 тестов (unit + E2E + регрессия)\n"
        "├── docs/                   # USER_GUIDE, INSTALL, TROUBLESHOOT\n"
        "├── presentation/           # PPTX, Speech.docx, Questions.docx\n"
        "└── .github/workflows/      # CI пайплайн (Ruff + Pytest)"
    )
    add_text_box(s9, 0.80, 1.98, 6.38, 4.65, tree_txt, size=10.5, color=TEXT_SOFT, font_name=FONT_MONO)

    kpis = [
        ("1 634", "Строк прод-кода (LOC) в 20 модулях src/ и config/", ACCENT_BLUE),
        ("87", "Функций и методов; средняя длина всего 15.49 строк", ACCENT_GREEN),
        ("2.28 / 6", "Средняя и пиковая цикломатическая сложность V_AST(G)", ACCENT_INDIGO),
        ("0.0%", "Функционального дублирования кода в бизнес-логике", ACCENT_AMBER),
    ]
    ky = 1.82
    for val, lbl, col in kpis:
        add_rect(s9, 7.52, ky, 5.16, 1.12, fill_color=CARD_BG, border_color=BORDER_SUB)
        add_text_box(s9, 7.70, ky + 0.14, 1.65, 0.82, val, size=23, color=col, bold=True, valign=MSO_ANCHOR.MIDDLE)
        add_text_box(s9, 9.40, ky + 0.14, 3.12, 0.82, lbl, size=12, color=TEXT_SOFT, valign=MSO_ANCHOR.MIDDLE)
        ky += 1.27

    # ---------- СЛАЙД 10. Реализация основных функций ----------
    s10 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s10, 10, "Инженерные решения в коде",
        "Реализация основных функций и жизненного цикла",
        "Иммутабельность состояния, защита от уязвимостей ввода и строгий граф Kanban",
    )
    add_card(
        s10, 0.65, 1.76, 3.85, 1.75,
        "Иммутабельность (Pure Core)",
        [("frozen=True:", "Task, User, Worklog обновляются через dataclasses.replace(), исключая гонки и побочные эффекты.")],
        accent=ACCENT_BLUE, title_size=14, body_size=11.5,
    )
    add_card(
        s10, 4.74, 1.76, 3.85, 1.75,
        "Криптография и валидация",
        [("PBKDF2 100k + ReDoS-safe:", "сверка без timing-утечек, запрет NaN/Inf/bool, защита пароля и email.")],
        accent=ACCENT_GREEN, title_size=14, body_size=11.5,
    )
    add_card(
        s10, 8.83, 1.76, 3.85, 1.75,
        "Обработка ошибок и лог",
        [("9 классов DomainError:", "безопасные сообщения клиенту, SensitiveDataFilter в application.log.")],
        accent=ACCENT_AMBER, title_size=14, body_size=11.5,
    )
    sm_cropped = crop_uniform_margins(ROOT_DIR / "docs" / "diagrams" / "state-machine.png", "state_machine_cropped.png", pad=22)
    add_fitted_image(
        s10,
        sm_cropped,
        0.65, 3.66, 12.03, 3.22,
        light_backdrop=True,
    )

    # ---------- СЛАЙД 11. Тестирование и результаты ----------
    s11 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s11, 11, "Верификация и метрики качества",
        "Тестирование и измеренные результаты",
        "Сочетание ручного негативного тестирования, 78 автотестов pytest-cov и замеров производительности",
    )
    tiles = [
        ("78 / 78", "Pass Rate: 100%", ACCENT_GREEN),
        ("96.0%", "Покрытие ветвлений", ACCENT_BLUE),
        ("0 ошибок", "Ruff CI Gate (C901 <= 6)", ACCENT_INDIGO),
        ("8.42 мс", "100 задач (~125 КБ RAM)", ACCENT_AMBER),
    ]
    tx = 0.65
    for tv, tl, tc in tiles:
        add_rect(s11, tx, 1.76, 2.85, 1.05, fill_color=CARD_BG, border_color=tc, border_pt=1.2)
        add_text_box(s11, tx + 0.12, 1.84, 2.6, 0.5, tv, size=22, color=tc, bold=True, align=PP_ALIGN.CENTER)
        add_text_box(s11, tx + 0.12, 2.36, 2.6, 0.35, tl, size=11.5, color=TEXT_SOFT, align=PP_ALIGN.CENTER)
        tx += 3.06

    add_card(
        s11, 0.65, 2.98, 4.45, 3.85,
        "Итоги верификации",
        [
            ("Ручное тестирование:", "16 сценариев, 20 тест-кейсов, все 9 дефектов BUG-001..009 устранены (DRE 100%)."),
            ("Покрытие модулей:", "app, auth и time_tracking — 100.0%; tasks — 99.3%; domain — 98.3%."),
            ("Производительность:", "200 ворклогов + Burndown за 20.37 мс; Auth PBKDF2 ~226 мс."),
            ("Эргономика CLI:", "подсказки сократили шаги перевода задачи на 25%."),
        ],
        accent=ACCENT_GREEN, title_size=15, body_size=12,
    )
    add_fitted_image(
        s11,
        ROOT_DIR / "docs" / "testing" / "screenshots" / "02_pytest_coverage_metrics_day12.png",
        5.32, 2.98, 7.36, 3.85,
        light_backdrop=False,
    )

    # ---------- СЛАЙД 12. Демонстрация приложения ----------
    s12 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s12, 12, "Практическая демонстрация",
        "Демонстрация работающего приложения",
        "Двухконтурный показ: интерактивный CLI (v1.0.0) и веб-прототип Kanban на GitHub Pages",
    )
    cli_focus = crop_vertical_slice(
        ROOT_DIR / "docs" / "testing" / "screenshots" / "03_cli_scenarios_1_2_day14.png",
        "cli_burndown_focus.png",
        0.54,
        0.96,
    )
    add_fitted_image(
        s12,
        cli_focus,
        0.65, 1.78, 5.80, 2.35,
        light_backdrop=False,
    )
    add_fitted_image(
        s12,
        ROOT_DIR / "docs" / "testing" / "screenshots" / "04_cli_scenario_3_errors_day14.png",
        0.65, 4.25, 5.80, 2.22,
        light_backdrop=False,
    )
    add_fitted_image(
        s12,
        ROOT_DIR / "docs" / "testing" / "screenshots" / "06_github_pages_live_day13.png",
        6.68, 2.15, 6.00, 3.80,
        light_backdrop=False,
    )
    add_text_box(
        s12, 0.65, 6.54, 5.80, 0.35,
        "CLI --interactive: статус, Worklog 90 мин, Burndown и защита от ошибок ввода",
        size=11, color=TEXT_SOFT, align=PP_ALIGN.CENTER,
    )
    add_text_box(
        s12, 6.68, 6.10, 6.00, 0.45,
        "Веб-демо (pahauniti.github.io/taskpulse-tracker): фильтры, WIP и RBAC",
        size=11, color=TEXT_SOFT, align=PP_ALIGN.CENTER,
    )

    # ---------- СЛАЙД 13. Достигнутые результаты ----------
    s13 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s13, 13, "Итоги реализации",
        "Достигнутые результаты к защите",
        "Проект прошёл полный жизненный цикл от ТЗ и UML-проектирования до релиза v1.0.0",
    )
    add_card(
        s13, 0.65, 1.80, 5.55, 5.05,
        "Что поставлено в релиз v1.0.0",
        [
            ("Стабильное ядро MVP:", "все критические требования MVP реализованы и покрыты тестами."),
            ("Git Flow + релиз:", "ветки develop / feature/*, PR #2, ручной разбор конфликта, тег v1.0.0 и GitHub Release."),
            ("Чистый CI/CD:", "автоматический запуск Ruff + Pytest на GitHub Actions (main, develop, release/*)."),
            ("Полная документация:", "CHANGELOG, RELEASE_NOTES, USER_GUIDE, INSTALLATION_GUIDE, TROUBLESHOOTING (проверены в .venv)."),
        ],
        accent=ACCENT_GREEN, title_size=16, body_size=13,
    )
    add_fitted_image(
        s13,
        ROOT_DIR / "docs" / "testing" / "screenshots" / "07_github_release_day13.png",
        6.45, 1.80, 6.23, 5.05,
        light_backdrop=False,
    )

    # ---------- СЛАЙД 14. Перспективы развития ----------
    s14 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s14, 14, "Дорожная карта (Roadmap)",
        "Ограничения v1.0.0 и перспективы развития",
        "Архитектурный фундамент позволяет масштабировать продукт без переписывания доменной логики",
    )
    add_card(
        s14, 0.65, 1.85, 5.2, 4.9,
        "Осознанные ограничения v1.0.0",
        [
            ("In-memory хранилище:", "данные живут в течение CLI-сеанса (--demo / --interactive)."),
            ("Консольный интерфейс:", "основное ядро работает в терминале; веб-сайт пока автономный."),
            ("Однопользовательский ввод:", "нет многопользовательских WebSocket-уведомлений в реальном времени."),
        ],
        accent=ACCENT_AMBER, title_size=16, body_size=13.5,
    )
    add_card(
        s14, 6.15, 1.85, 6.53, 4.9,
        "План развития (v1.1.0 — v2.0.0)",
        [
            ("v1.1.0 — REST API на FastAPI:", "активация маршрутов src/server/api/routes.py поверх существующего фасада TaskPulseApp."),
            ("v1.2.0 — PostgreSQL 16 + Alembic:", "запуск контейнера из docker-compose.yml и реализация Repository без смены контрактов."),
            ("v1.3.0 — Связка Web UI с backend:", "подключение уже готового веб-прототипа HTML/JS к живому серверу API."),
            ("v2.0.0 — Интеграции и уведомления:", "GitHub Webhooks (Component Diagram) и экспорт спринт-отчётов."),
        ],
        accent=ACCENT_BLUE, title_size=16, body_size=13.5,
    )

    # ---------- СЛАЙД 15. Заключение ----------
    s15 = prs.slides.add_slide(blank)
    set_slide_bg(s15, BG_DARK)
    add_rect(s15, 0.0, 0.0, 13.333, 0.08, fill_color=ACCENT_GREEN, border_color=None, rounded=False)

    add_text_box(
        s15, 0.85, 1.05, 11.6, 0.4,
        "ЗАКЛЮЧЕНИЕ И ГОТОВНОСТЬ К ВНЕДРЕНИЮ",
        size=12, color=ACCENT_GREEN, bold=True, align=PP_ALIGN.CENTER,
    )
    add_text_box(
        s15, 0.85, 1.55, 11.6, 0.85,
        "TaskPulse v1.0.0 готов к эксплуатации и развитию",
        size=34, color=TEXT_MAIN, bold=True, align=PP_ALIGN.CENTER,
    )

    sum_cards = [
        ("Надёжное ядро", "1 634 LOC · Ruff 0 errors\nЧистая архитектура + DI", ACCENT_BLUE),
        ("Проверенное качество", "78 / 78 автотестов\n96.0% покрытие ветвлений", ACCENT_GREEN),
        ("Полная поставка", "GitHub Release v1.0.0\nPages Demo + 3 руководства", ACCENT_INDIGO),
    ]
    sx = 0.85
    for st, sb, sc in sum_cards:
        add_rect(s15, sx, 2.75, 3.65, 1.65, fill_color=CARD_BG, border_color=sc, border_pt=1.2)
        add_text_box(s15, sx + 0.2, 2.95, 3.25, 0.4, st, size=16, color=sc, bold=True, align=PP_ALIGN.CENTER)
        add_text_box(s15, sx + 0.2, 3.45, 3.25, 0.75, sb, size=13, color=TEXT_SOFT, align=PP_ALIGN.CENTER)
        sx += 3.98

    add_rect(s15, 1.85, 4.80, 9.63, 1.35, fill_color=CARD_ALT, border_color=BORDER_SUB)
    add_text_box(
        s15, 2.05, 4.92, 9.23, 1.1,
        "GitHub:  https://github.com/PAHAUNITI/taskpulse-tracker  (тег v1.0.0)\n"
        "Веб-демо:  https://pahauniti.github.io/taskpulse-tracker/",
        size=13, color=TEXT_MAIN, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
    )
    add_text_box(
        s15, 0.85, 6.45, 11.6, 0.5,
        "Спасибо за внимание! Готов продемонстрировать работу программы и ответить на вопросы комиссии.",
        size=15, color=ACCENT_BLUE, bold=True, align=PP_ALIGN.CENTER,
    )
    add_text_box(
        s15, 10.68, 7.10, 2.0, 0.3,
        f"15 / {TOTAL_SLIDES}",
        size=10, color=ACCENT_BLUE, bold=True, align=PP_ALIGN.RIGHT,
    )

    prs.save(OUT_PPTX)
    print(f"[+] Презентация сохранена ({len(prs.slides)} слайдов): {OUT_PPTX}")
    return OUT_PPTX


if __name__ == "__main__":
    build_presentation()
