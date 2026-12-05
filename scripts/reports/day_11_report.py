"""
Генератор официального отчета по практике: День 11.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Инспекция программного кода и рефакторинг».
"""

import ctypes
import os
import shutil

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def set_cell_background(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=105, right=105):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for m, val in [
        ("w:top", top),
        ("w:bottom", bottom),
        ("w:left", left),
        ("w:right", right),
    ]:
        node = OxmlElement(m)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def set_table_borders(table, color="CBD5E1"):
    tbl_pr = table._tbl.tblPr
    tbl_borders = OxmlElement("w:tblBorders")
    for border_name in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        border = OxmlElement(f"w:{border_name}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:space"), "0")
        border.set(qn("w:color"), color)
        tbl_borders.append(border)
    tbl_pr.append(tbl_borders)


def add_header(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.bold = True
    if level == 1:
        run.font.size = Pt(15)
        run.font.color.rgb = RGBColor(15, 23, 42)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    elif level == 2:
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(30, 41, 59)
    else:
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(51, 65, 85)
    return p


def add_body_p(doc, text, bold_prefix="", indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.first_line_indent = Inches(0.49) if indent else Inches(0)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    if bold_prefix:
        r_prefix = p.add_run(bold_prefix)
        r_prefix.font.name = "Times New Roman"
        r_prefix.font.size = Pt(12)
        r_prefix.bold = True

    r_text = p.add_run(text)
    r_text.font.name = "Times New Roman"
    r_text.font.size = Pt(12)
    return p


def add_callout(doc, text, title=""):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="94A3B8")
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, "F1F5F9")
    set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(2)
    if title:
        r_t = p.add_run(f"{title}\n")
        r_t.font.name = "Times New Roman"
        r_t.font.size = Pt(11.5)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(15, 23, 42)
    r_b = p.add_run(text)
    r_b.font.name = "Times New Roman"
    r_b.font.size = Pt(10.8)
    r_b.font.color.rgb = RGBColor(30, 41, 59)
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def add_image_box(doc, img_path, caption, width_in=6.2):
    if not os.path.exists(img_path):
        print(f"[!] Предупреждение: изображение не найдено {img_path}")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    run_img = p_img.add_run()
    run_img.add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r_cap = p_cap.add_run(caption)
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(10.5)
    r_cap.italic = True


def render_styled_table(doc, headers, rows_data, col_widths_in, highlight_col=None):
    table = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color="94A3B8")

    for idx, title in enumerate(headers):
        cell = table.rows[0].cells[idx]
        set_cell_background(cell, "1E293B")
        set_cell_margins(cell, 80, 80, 85, 85)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(title)
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)

    for row_idx, row_vals in enumerate(rows_data, start=1):
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate(row_vals):
            cell = table.rows[row_idx].cells[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 65, 65, 80, 80)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.0)
            if col_idx == 0:
                r.bold = True
            if highlight_col is not None and col_idx == highlight_col:
                r.bold = True
                if "Высокий" in val:
                    r.font.color.rgb = RGBColor(185, 28, 28)
                elif "0 (" in val or "75 passed" in val or "Пройден" in val or "31 " in val:
                    r.font.color.rgb = RGBColor(16, 125, 85)
                elif "Средний" in val:
                    r.font.color.rgb = RGBColor(180, 83, 9)

    for row in table.rows:
        for idx, width_val in enumerate(col_widths_in):
            row.cells[idx].width = Inches(width_val)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def build_title_page(doc):
    title_p1 = doc.add_paragraph()
    title_p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = title_p1.add_run(
        "ДЕПАРТАМЕНТ ОБРАЗОВАНИЯ И НАУКИ\n"
        "ГОСУДАРСТВЕННОЕ БЮДЖЕТНОЕ ПРОФЕССИОНАЛЬНОЕ ОБРАЗОВАТЕЛЬНОЕ УЧРЕЖДЕНИЕ\n\n\n"
    )
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r1.bold = True

    title_p2 = doc.add_paragraph()
    title_p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = title_p2.add_run("ОТЧЕТ ПО ПРАКТИЧЕСКОЙ РАБОТЕ\n")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(16)
    r2.bold = True

    r2_sub = title_p2.add_run(
        "День 11. Инспекция программного кода и рефакторинг\n\n"
    )
    r2_sub.font.name = "Times New Roman"
    r2_sub.font.size = Pt(13)
    r2_sub.bold = True

    title_theme = doc.add_paragraph()
    title_theme.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_theme_lbl = title_theme.add_run("Тема индивидуального программного проекта:\n")
    r_theme_lbl.font.name = "Times New Roman"
    r_theme_lbl.font.size = Pt(12)
    r_theme_val = title_theme.add_run(
        "«Система контроля и распределения задач для командной разработки\n"
        "(Lightweight Issue Tracker / Kanban) — TaskPulse»\n\n\n\n"
    )
    r_theme_val.font.name = "Times New Roman"
    r_theme_val.font.size = Pt(14)
    r_theme_val.bold = True

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_meta.paragraph_format.line_spacing = 1.3
    r_meta = p_meta.add_run(
        "Выполнил: студент группы ИСП 431\n"
        "Специальность: 09.02.07\n"
        "«Информационные системы и программирование»\n"
        "Коновалов П. С.\n\n"
        "Проверил: преподаватель\n"
        "Роман Владимирович\n\n\n\n\n"
    )
    r_meta.font.name = "Times New Roman"
    r_meta.font.size = Pt(12)

    p_city = doc.add_paragraph()
    p_city.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_city = p_city.add_run("2026 г.")
    r_city.font.name = "Times New Roman"
    r_city.font.size = Pt(12)

    doc.add_page_break()


def add_theory_section(doc):
    add_header(doc, "2. Теоретическая часть", level=1)

    add_header(doc, "2.1. Инспекция программного кода (Code Review)", level=2)
    add_body_p(
        doc,
        "Инспекция программного кода (Code Review) — это систематическая проверка исходного кода "
        "разработчиками или автоматизированными анализаторами с целью выявления ошибок проектирования, "
        "нарушений стандартов кодирования, уязвимостей безопасности и ухудшения читаемости до того, "
        "как изменения попадут в основную ветку проекта.",
    )
    add_body_p(
        doc,
        "В отличие от тестирования, которое проверяет поведение программы при запуске на заданных "
        "входных данных (динамический анализ), инспекция оценивает саму структуру исходного текста "
        "без его исполнения (статическая проверка). Тестирование показывает, работает ли функция сейчас; "
        "Code Review отвечает на вопрос, насколько безопасно, понятно и предсказуемо этот код можно "
        "поддерживать и расширять через полгода.",
    )
    add_body_p(
        doc,
        "На практике применяются формальная инспекция по чек-листу, проверка Pull Request (PR Review), "
        "сквозной просмотр (Walkthrough) и парное программирование. Автор отвечает за чистоту, "
        "декомпозицию и подготовку изменений, а проверяющий — за объективную оценку соответствия "
        "архитектурным контрактам, стандартам стиля и отсутствию скрытых побочных эффектов.",
    )

    add_header(doc, "2.2. Стандарты кодирования", level=2)
    add_body_p(
        doc,
        "Стандарты кодирования задают единые правила оформления и структуры кода для всей команды. "
        "Для Python ключевым отраслевым ориентиром выступает PEP 8, дополняемый проектным регламентом "
        "(в проекте TaskPulse — документ docs/CODING_STANDARDS.md). Единообразие достигается за счёт "
        "следующих требований:",
    )
    standards = [
        "единообразное именование сущностей (PascalCase для классов, snake_case для функций и переменных, UPPER_SNAKE_CASE для констант);",
        "предсказуемая слоистая структура каталогов (разделение domain, modules, infrastructure, config);",
        "ограничение длины строки (100 символов), 4-пробельные отступы и группировка импортов (stdlib -> third-party -> local);",
        "отсутствие неиспользуемых импортов, переменных и мёртвого кода, ограничение размера функций (<= 50 строк) и глубины вложенности (<= 2–3 уровней);",
        "разделение ответственности между модулями и наличие docstrings единого формата для публичного API.",
    ]
    for s in standards:
        add_body_p(doc, f"— {s}", indent=True)

    add_header(doc, "2.3. Проблемы качества кода (Code Smells)", level=2)
    add_body_p(
        doc,
        "«Запахи кода» (Code Smells) — это симптомы внутренних проблем в структуре программы, "
        "которые не обязательно вызывают немедленный сбой, но резко замедляют развитие продукта и "
        "провоцируют регрессионные баги при правках:",
    )
    smells = [
        "Дублирование логики (Duplicate Code): изменение правила (например, проверки прав роли или regex) в одном месте оставляет старую версию в другом.",
        "Сверхдлинные функции и большие классы (Long Method / Large Class): объединяют ввод-вывод, валидацию и бизнес-логику, затрудняя модульное тестирование.",
        "Избыточная вложенность условий (Deep Nesting): цепочки if/else маскируют реальные ветки выполнения и ломают читаемость.",
        "Мёртвый и недостижимый код (Dead Code): оставшиеся после ранних итераций функции, переменные и импорты путают разработчиков и искажают отчёт о покрытии тестами.",
        "Магические числа и строки (Magic Numbers / Values): неименованные литералы вроде 6, 128, 1440 или 'prj_main' без контекста затрудняют понимание и изменение политик.",
        "Размытая ответственность и длинные списки параметров (Long Parameter List): сигнализируют о необходимости выделения структур данных (DTO) или вспомогательных функций.",
    ]
    for sm in smells:
        add_body_p(doc, f"— {sm}", indent=True)

    add_header(doc, "2.4. Рефакторинг", level=2)
    add_body_p(
        doc,
        "Рефакторинг (по определению Мартина Фаулера) — это процесс контролируемого изменения внутренней "
        "структуры программы, направленный на упрощение понимания и удешевление сопровождения без "
        "изменения её наблюдаемого внешнего поведения. Ключевое отличие от исправления дефекта (bugfix) "
        "или разработки новой фичи состоит в том, что пользовательские сценарии и контракты остаются "
        "прежними (за исключением явно выделенных сопутствующих мелких исправлений).",
    )
    add_body_p(
        doc,
        "К классическим приёмам относятся: Extract Function (выделение повторяющейся проверки в хелпер), "
        "Remove Duplicate Code (устранение дубликатов), Remove Dead Code (удаление недостижимых веток и "
        "лишних импортов), Replace Magic Number with Constant (именованные константы), Simplify Conditional "
        "и Clean Config. После каждого шага рефакторинга обязателен повторный прогон полного набора "
        "автотестов (Regression Testing) для доказательства того, что внешняя логика не нарушена.",
    )


def build_day11_report():
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.79)
        section.bottom_margin = Inches(0.79)
        section.left_margin = Inches(1.18)
        section.right_margin = Inches(0.59)

    print("[*] Формирование титульного листа Дня 11...")
    build_title_page(doc)

    # 1. Цель и задачи работы
    add_header(doc, "1. Цель и задачи работы", level=1)
    add_body_p(
        doc,
        "Проведение комплексной инспекции исходного кода проекта «TaskPulse», проверка "
        "соблюдения стандартов кодирования, выявление проблем качества (Code Smells) с помощью "
        "ручного чек-листа и статического анализатора, а также выполнение рефакторинга отдельных "
        "модулей с сохранением существующей функциональности и обязательным регрессионным контролем.",
        bold_prefix="Тема дня (04.12.2026): ",
    )
    add_body_p(
        doc,
        "В рамках практики выполнены все этапы инженерного цикла: фиксация чистого состояния сборки, "
        "составление 32-пунктового чек-листа проверки кода, ручная инспекция 10 исходных модулей, "
        "статический анализ Ruff 0.17.6 (по стандарту 100 символов), приоритизация 10 находок (CR-01..CR-10), "
        "изолированный рефакторинг в ветке refactor/code-quality, настройка Ruff в CI (GitHub Actions), "
        "повторный прогон 75 автотестов и сравнительный анализ показателей «До / После».",
    )

    # 2. Теоретическая часть
    add_theory_section(doc)

    # 3. Описание проекта и подготовка среды
    add_header(doc, "3. Подготовка проекта и исходное состояние (Задание 1)", level=1)
    add_body_p(
        doc,
        "Объектом инспекции является модульный Kanban/Issue-трекер «TaskPulse v1.0.0», реализованный "
        "на языке Python по слоистой архитектуре (Facade + Dependency Injection + иммутабельные доменные "
        "модели). Перед началом инспекции проверено состояние основной ветки main (коммит 5c354ec) "
        "и создана отдельная рабочая ветка refactor/code-quality.",
    )
    env_rows = [
        ("Операционная система", "Windows 11 Pro (сборка 10.0.26100)"),
        ("Интерпретатор и тестовый стек", "Python 3.12.10, pytest 9.2.0, pytest-cov 7.1.0"),
        ("Статический анализатор", "Ruff 0.17.6 (конфигурация PEP 8, Pyflakes, isort, bugbear, simplify, complexity)"),
        ("Базовый коммит и ветка", "main (5c354ec) -> ветка инспекции refactor/code-quality"),
        ("Исходное состояние сборки", "74 passed (95.0% statements, 93.8% branches), python -m src.main --demo -> PASS"),
        ("Официальный стандарт проекта", "docs/CODING_STANDARDS.md (лимит строки 100 симв., <= 800 строк/файл, Google Docstrings)"),
    ]
    render_styled_table(doc, ["Параметр среды", "Значение"], env_rows, [2.2, 4.4])

    # 4. Чек-лист инспекции
    add_header(doc, "4. Чек-лист инспекции программного кода (Задание 2)", level=1)
    add_body_p(
        doc,
        "Для формализованного Code Review составлен документ docs/CODE_REVIEW_CHECKLIST.md на 32 пункта "
        "по всем 10 обязательным категориям оценки качества: именование, структура, читаемость, архитектура, "
        "повторное использование и отсутствие лишнего кода, обработка ошибок, безопасность, производительность, "
        "документирование и тестируемость.",
    )
    add_body_p(
        doc,
        "До начала рефакторинга по чек-листу зафиксирован срез: 20 пунктов «Выполнено», 11 пунктов "
        "«Не выполнено» (нарушения длины строк, сортировки импортов, дублирования RBAC-проверки OBSERVER, "
        "магических чисел, конфига NODE_ENV, мёртвого кода в валидации) и 1 пункт «Не применимо» "
        "(проверка CSRF/SQL-инъекций до подключения веб-слоя и СУБД).",
    )
    shots_dir = os.path.join(BASE_DIR, "docs", "testing", "screenshots")
    add_image_box(
        doc,
        os.path.join(shots_dir, "03_checklist_preview_day11.png"),
        "Рисунок 1 — Фрагмент 32-пунктового чек-листа инспекции кода docs/CODE_REVIEW_CHECKLIST.md",
        width_in=6.1,
    )

    # 5. Ручная инспекция кода
    add_header(doc, "5. Проведение инспекции и выявленные проблемы (Задание 3)", level=1)
    add_body_p(
        doc,
        "Вручную проинспектированы 10 ключевых модулей системы (при норме не менее 5): "
        "config/settings.py, src/domain/contracts.py, src/domain/exceptions.py, src/domain/validators.py, "
        "src/modules/auth/security.py, src/modules/auth/service.py, src/modules/tasks/validation.py, "
        "src/modules/tasks/service.py, src/modules/time_tracking/service.py и analytics.py, а также "
        "фасад src/app.py, CLI src/main.py и набор тестов tests/. Результаты зафиксированы в отчёте "
        "docs/CODE_REVIEW_REPORT.md.",
    )
    cr_rows = [
        ("CR-01", "config/settings.py", "Чужая переменная NODE_ENV; два разных дефолтных jwt_secret; нет PASSWORD_SALT_ROUNDS", "Конфиг / Архитектура", "Высокий"),
        ("CR-02", "auth/security.py", "Неиспользуемая validate_email_format() со слабым regex дублирует validate_email_address()", "Дублирование / Dead Code", "Высокий"),
        ("CR-03", "contracts.py, tasks/service.py, time_tracking/service.py", "Повтор проверки role == OBSERVER в 4 методах и дублирование логики VALID_STATUS_TRANSITIONS", "Дублирование (DRY)", "Высокий"),
        ("CR-04", "tasks/validation.py:29-30", "Недостижимая ветка if round(valid_hours * 60) < 1: после min_value=0.02", "Мёртвый код", "Средний"),
        ("CR-05", "src/main.py", "Магические значения ('prj_main', 40.0, 'admin', 'admin12345') и вывод (0.0166667ч) (BUG-009)", "Magic Values / UI", "Средний"),
        ("CR-06", "src/app.py:66", "При wip_limit_default = 0 колонка CODE_REVIEW получала лимит 1 вместо 0 (BUG-009)", "Логика / Конфиг", "Средний"),
        ("CR-07", "security.py, service.py, validators.py", "Неименованные числовые границы (6, 128, 3, 50, 1440, 16, 24) в проверках", "Magic Numbers", "Средний"),
        ("CR-08", "tests/*.py (6 файлов)", "6 неиспользуемых импортов (F401) и неиспользуемая распаковка h2 (RUF059)", "Лишний код", "Средний"),
        ("CR-09", "src/, config/, tests/", "20 несортированных импортов (I001), 57 строк > 100 симв. (E501), 3 пробельных строки (W293)", "Форматирование PEP 8", "Средний"),
        ("CR-10", "contracts.py, tasks/service.py, app.py", "Длинные списки параметров (PLR0913: create_task принимает 11 аргументов)", "Сигнатуры API", "Низкий"),
    ]
    render_styled_table(
        doc,
        ["ID", "Файл / Модуль", "Суть проблемы качества", "Категория", "Приоритет"],
        cr_rows,
        [0.65, 1.35, 2.55, 1.25, 0.80],
        highlight_col=4,
    )

    # 6. Статический анализ Ruff
    add_header(doc, "6. Автоматический статический анализ кода Ruff (Задание 4)", level=1)
    add_body_p(
        doc,
        "Для объективной проверки соблюдения PEP 8, чистоты импортов, цикломатической сложности и "
        "поиска скрытых дефектов применён анализатор Ruff 0.17.6 с порогом длины строки 100 символов "
        "(по стандарту CODING_STANDARDS.md). Базовый прогон перед правками зафиксировал 122 реальных "
        "предупреждения по целевым группам правил E, W, F, I, B, SIM, C90, PLR, RUF059.",
    )
    add_callout(
        doc,
        "1. E501 (57 замечаний > 100 символов) — устраняются переносом и форматированием согласно стандарту проекта.\n"
        "2. PLR2004 (30 замечаний) — 2 магических порога (6 и 128) в auth/security.py вынесены в константы, а числовые значения в assert тестовых файлов исключены через per-file-ignores для tests/**.\n"
        "3. I001 (20 замечаний) и W293 (3 замечания) — несортированные импорты и хвостовые пробелы полностью устраняются.\n"
        "4. F401 (6 импортов) и RUF059 (1 переменная h2) — реально неиспользуемый код в тестах, подлежит удалению.\n"
        "5. RUF001 / RUF002 (кириллица) — отфильтрованы в pyproject.toml как ложные срабатывания на русскоязычные строки и докстринги.\n"
        "6. PLR0913 (5 сигнатур в src/) — сознательно сохранены без поломки контрактов существующих 75 тестов и описаны как точка перехода к DTO на этапе REST API.",
        title="Классификация находок статического анализатора (Всего: 122 замечания до правок)",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "01_ruff_before_day11.png"),
        "Рисунок 2 — Сводка предупреждений Ruff 0.17.6 до рефакторинга (122 замечания)",
        width_in=6.2,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "02_code_before_refactor_day11.png"),
        "Рисунок 3 — Примеры выявленных проблем качества кода (CR-01, CR-02, CR-04, CR-06) до правки",
        width_in=6.1,
    )

    # 7. Рефакторинг кода
    add_header(doc, "7. Выполнение рефакторинга и обновление CI (Задания 5–6)", level=1)
    add_body_p(
        doc,
        "На основании отчёта инспекции составлен план рефакторинга и последовательно устранены все 9 "
        "приоритетных проблем качества (CR-01..CR-09) с применением 5 проверенных техник рефакторинга. "
        "Все изменения выполнены в ветке refactor/code-quality малыми проверяемыми шагами.",
    )
    ref_rows = [
        ("CR-01", "Clean Config / Magic Values", "config/settings.py", "APP_ENV приоритетнее fallback NODE_ENV; единая DEFAULT_JWT_SECRET; чтение PASSWORD_SALT_ROUNDS"),
        ("CR-02", "Remove Duplicate Code", "auth/security.py", "Удалена слабая regex из validate_email_format(); делегирование в единый validate_email_address()"),
        ("CR-03", "Extract Function + DRY", "domain/validators.py, tasks/service.py, time_tracking/service.py", "Выделен общий доменный хелпер ensure_not_observer(); move_task_status() переведён на transition_task_status()"),
        ("CR-04", "Remove Dead Code", "tasks/validation.py", "Удалён недостижимый if round(valid_hours * 60) < 1:; покрытие файла выросло с 83.3% до 100.0%"),
        ("CR-05", "Magic Number + Format", "src/main.py", "Константы DEFAULT_PROJECT_ID, DEFAULT_SPRINT_CAPACITY_HOURS и др.; округление оценки на доске (0.02ч)"),
        ("CR-06", "Simplify Conditional", "src/app.py", "При wip_limit_default = 0 колонка CODE_REVIEW также получает 0 (закрыт BUG-009)"),
        ("CR-07", "Replace Magic Number", "security.py, service.py, validators.py, time_tracking/service.py", "Все границы (MIN_PASSWORD_LEN=6, MAX_PASSWORD_LEN=128, MAX_WORKLOG_MINUTES=1440 и др.) вынесены в константы"),
        ("CR-08 / CR-09", "Clean Imports & PEP 8", "Весь src/, config/, tests/", "Удалены 6 F401, исправлен _h2, убраны 3 W293, отсортированы 20 I001, перенесены 57 строк > 100 симв."),
    ]
    render_styled_table(
        doc,
        ["ID", "Приём рефакторинга", "Затронутые файлы", "Суть внесённого улучшения"],
        ref_rows,
        [0.65, 1.35, 1.55, 3.05],
    )
    add_body_p(
        doc,
        "Дополнительно закреплена инфраструктура контроля качества: в pyproject.toml добавлена секция "
        "[tool.ruff] (line-length = 100), в requirements-dev.txt добавлен ruff>=0.15.0, а в пайплайн "
        "CI .github/workflows/tests.yml добавлен обязательный шаг `ruff check src/ tests/ config/` до запуска "
        "pytest. В tests/test_manual_fixes_day9.py добавлен 75-й тест `test_bug_009_board_rounding_and_zero_wip_config`.",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "04_code_after_refactor_day11.png"),
        "Рисунок 4 — Участки исходного кода после рефакторинга (CR-01, CR-02, CR-03, CR-04, CR-06)",
        width_in=6.1,
    )

    # 8. Сравнение До и После
    add_header(doc, "8. Сравнение показателей качества «До» и «После» (Задание 7)", level=1)
    add_body_p(
        doc,
        "Повторный аудит подтвердил полную ликвидацию замечаний статического анализатора при сохранении "
        "внешнего поведения программы и увеличении покрытия ветвлений. Подробные данные сведены в "
        "документе docs/REFACTORING_REPORT.md и таблице ниже.",
    )
    cmp_rows = [
        ("Предупреждения Ruff (src/, tests/, config/)", "122", "0 (All checks passed!)"),
        ("Нарушения длины строки E501 (> 100 симв.)", "57", "0"),
        ("Неотсортированные импорты I001", "20", "0"),
        ("Мёртвые импорты F401 и переменная RUF059", "7 (6 + 1)", "0"),
        ("Магические числа PLR2004 в рабочем коде src/", "2 (+ дубли дефолтов)", "0"),
        ("Дублирующиеся и мёртвые ветки (CR-02..CR-04)", "3", "0"),
        ("Пункты чек-листа инспекции (из 32)", "20 выполнено", "31 выполнено (1 неприменим)"),
        ("Прогон автотестов pytest", "74 passed (93.8% branches)", "75 passed (95.1% branches)"),
        ("Проверка сценария python -m src.main --demo", "Пройден (exit code 0)", "Пройден (5/5 PASS, exit code 0)"),
    ]
    render_styled_table(
        doc,
        ["Показатель качества", "До рефакторинга (5c354ec)", "После рефакторинга (refactor/code-quality)"],
        cmp_rows,
        [2.7, 1.9, 2.0],
        highlight_col=2,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "05_ruff_and_pytest_after_day11.png"),
        "Рисунок 5 — Повторная проверка после рефакторинга: Ruff 0 errors, Pytest 75 passed, --demo PASS",
        width_in=6.2,
    )
    add_body_p(
        doc,
        "Что осталось в перечне наблюдений и почему: длинные списки параметров (PLR0913 — 5 функций: "
        "create_task, TaskService.create_task, TaskPulseApp.create_ticket, register_user, validate_number_range) "
        "сознательно оставлены до введения DTO-схем REST API, чтобы не сломать обратную совместимость в 75 тестах; "
        "неиспользуемый обработчик _cli_switch_user в src/main.py оставлен для интерактивного режима CLI.",
    )

    # 9. Контроль работоспособности и фиксация в Git
    add_header(doc, "9. Контроль работоспособности и фиксация изменений (Задание 8)", level=1)
    add_body_p(
        doc,
        "После завершения всех правок выполнен полный финальный цикл проверки: анализатор Ruff "
        "вернул код завершения 0 («All checks passed!»), регрессионный прогон pytest прошёл на 100% "
        "(75 passed, 95.1% branch coverage), а демонстрационный запуск `python -m src.main --demo` "
        "подтвердил корректное прохождение всех 5 сквозных сценариев без единого регрессионного сбоя.",
    )
    add_body_p(
        doc,
        "Изменения зафиксированы на ветке refactor/code-quality осмысленным коммитом "
        "«refactor: improve code quality» и объединены с основной веткой main.",
    )

    # 10. Ответы на контрольные вопросы
    add_header(doc, "10. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Что такое инспекция программного кода?",
            "Инспекция программного кода (Code Review) — это систематическая статическая проверка "
            "исходного текста программы человеком или анализатором с целью поиска ошибок логики, "
            "нарушений стандартов кодирования, избыточной сложности, дублирования и проблем безопасности "
            "до интеграции кода в основную ветку.",
        ),
        (
            "2. Чем Code Review отличается от тестирования?",
            "Тестирование является динамическим методом проверки: оно запускает программу и сравнивает "
            "результаты работы с ожиданием на конкретных входных данных. Code Review — статическая оценка "
            "самого исходного кода без запуска, которая проверяет архитектуру, читаемость, соблюдение "
            "стандартов, именование и потенциальные скрытые дефекты (например, мёртвый код CR-04 или слабый "
            "regex CR-02, которые тесты могли не затронуть).",
        ),
        (
            "3. Что такое Code Smell?",
            "Code Smell («запах кода») — это характерный признак в структуре исходного кода, который "
            "формально не мешает программе компилироваться и работать сейчас, но указывает на более "
            "глубокую проблему проектирования: дублирование кода, магические числа, сверхдлинные функции, "
            "глубокую вложенность или неиспользуемые сущности.",
        ),
        (
            "4. Почему дублирование кода считается проблемой?",
            "Потому что при изменении бизнес-правила разработчику приходится искать и обновлять все "
            "копии алгоритма. Рано или поздно одну из копий забывают исправить (как слабый regex в "
            "validate_email_format() и дубли проверки роли OBSERVER в CR-02/CR-03), что порождает "
            "рассинхронизированное поведение и трудноуловимые ошибки.",
        ),
        (
            "5. Что такое принцип единственной ответственности?",
            "Принцип единственной ответственности (Single Responsibility Principle, SRP) означает, что "
            "каждый модуль, класс или функция должен решать одну чётко очерченную задачу и иметь только "
            "одну причину для изменения (например, отделение domain/validators.py от логики сервисов и "
            "консольного интерфейса main.py).",
        ),
        (
            "6. Для чего используется статический анализ?",
            "Статический анализ (линтеры вроде Ruff) автоматически сканирует исходный код без его "
            "выполнения, мгновенно находя синтаксические аномалии, неиспользуемые импорты и переменные, "
            "нарушения форматирования PEP 8, слишком сложные ветвления и магические литералы. Включённый "
            "в CI, он не пропускает небрежный код в основную ветку.",
        ),
        (
            "7. Чем рефакторинг отличается от исправления функциональной ошибки?",
            "Исправление ошибки (Bug Fix) изменяет внешнее наблюдаемое поведение программы, устраняя "
            "неправильный результат работы. Рефакторинг изменяет внутреннюю структуру кода (читаемость, "
            "модульность, удаление дублей и констант), строго сохраняя прежнее внешнее поведение.",
        ),
        (
            "8. Что такое Magic Number?",
            "Magic Number («магическое число») — это неименованный числовой литерал в коде (например, "
            "6, 128, 1440 или 0.02), физический и бизнес-смысл которого неочевиден без комментариев. Замена "
            "его на константу (MIN_PASSWORD_LEN = 6, MAX_WORKLOG_MINUTES = 1440) делает код самодокументируемым "
            "и упрощает изменение политики в одной точке.",
        ),
        (
            "9. Почему после рефакторинга необходимо повторно запускать тесты?",
            "Даже незначительная структурная перестановка, перенос условий или замена дубликата способна "
            "случайно изменить порядок проверок или краевой случай. Повторный запуск всех автотестов "
            "(Regression Testing) служит объективным доказательством того, что внешняя логика осталась прежней.",
        ),
        (
            "10. Может ли программа работать правильно, но иметь низкое качество исходного кода?",
            "Да. Именно так выглядел TaskPulse до Дня 11: все 74 теста проходили успешно, однако в коде "
            "присутствовали 122 замечания Ruff, дубликат проверки роли OBSERVER в 4 местах, мёртвая ветка "
            "в validation.py, слабый regex-дубликат и расходящийся jwt_secret в конфиге. Без рефакторинга "
            "стоимость дальнейшей доработки такого кода стремительно растёт.",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 11. Итоговые выводы
    add_header(doc, "11. Итоговые выводы", level=1)
    add_body_p(
        doc,
        "В ходе одиннадцатого дня производственной практики выполнена полная инспекция исходного кода "
        "проекта «TaskPulse v1.0.0» по 32-пунктовому чек-листу и правилам статического анализатора Ruff 0.17.6. "
        "Выявлены 10 проблем качества (CR-01..CR-10) и 122 замечания статического анализа.",
    )
    add_body_p(
        doc,
        "В изолированной ветке refactor/code-quality устранены 9 приоритетных проблем (CR-01..CR-09): "
        "очищена конфигурация settings.py, удалён дубликат валидации email и мёртвая ветка в tasks/validation.py, "
        "вынесена единая проверка прав ensure_not_observer(), все пороги оформлены константами, отформатированы "
        "импорты и длинные строки, а также настроен запуск Ruff в GitHub Actions. Итоговая проверка подтвердила "
        "0 предупреждений Ruff, 75/75 пройденных тестов pytest (95.1% покрытия ветвлений) и сохранность всех "
        "E2E-сценариев --demo.",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-11-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет Дня 11 сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День11_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day11_report()
