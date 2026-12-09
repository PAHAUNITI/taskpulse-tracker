"""
Генератор официального отчета по практике: День 15.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Подготовка презентации и защита программного проекта».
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


def add_bullet_p(doc, text, bold_prefix=""):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.first_line_indent = Inches(-0.18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    r_b = p.add_run("• ")
    r_b.font.name = "Times New Roman"
    r_b.font.size = Pt(12)
    r_b.bold = True

    if bold_prefix:
        r_prefix = p.add_run(bold_prefix)
        r_prefix.font.name = "Times New Roman"
        r_prefix.font.size = Pt(12)
        r_prefix.bold = True

    r_text = p.add_run(text)
    r_text.font.name = "Times New Roman"
    r_text.font.size = Pt(12)
    return p


def add_image_box(doc, img_path, caption, width_in=6.2):
    if not os.path.exists(img_path):
        raise FileNotFoundError(f"Отсутствует обязательный скриншот: {img_path}")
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
            set_cell_margins(cell, 60, 60, 75, 75)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.0)
            if col_idx == 0:
                r.bold = True
            if highlight_col is not None and col_idx == highlight_col:
                r.bold = True
                if any(k in val for k in ("Исправлено", "Пройден", "Соблюдён")):
                    r.font.color.rgb = RGBColor(16, 125, 85)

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
        "День 15. Подготовка презентации и защита программного проекта\n\n"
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
    add_body_p(
        doc,
        "Техническая презентация программного продукта строится по логической дуге «проблема -> цель "
        "-> архитектурное решение -> доказательство работоспособности (тесты и демо) -> перспективы». "
        "В отличие от рекламного питча, инженерный доклад требует точной терминологии, опоры на "
        "измеренные метрики и визуализации архитектуры через UML/схемы компонентов вместо перегруженных "
        "текстовых полотен: слайды служат визуальным якорем, а детальный разбор звучит в устной речи.",
    )
    add_body_p(
        doc,
        "При демонстрации ПО необходимо показывать заранее подготовленные сквозные сценарии — от "
        "штатного создания и модификации данных до контролируемого перехвата ошибочных действий "
        "пользователя, обязательно имея автономный резервный комплект (PDF и скриншоты). Типичные "
        "ошибки на защите (зачитывание текста со слайдов, превышение регламента 7–10 минут, попытка "
        "скрыть реальные ограничения) преодолеваются аргументацией технологического выбора через "
        "требования задачи (YAGNI, stdlib-first), честным признанием границ MVP и заранее проведённым "
        "хронометражем репетиции.",
    )


def build_day15_report():
    doc = docx.Document()
    for section in doc.sections:
        section.top_margin = Inches(0.79)
        section.bottom_margin = Inches(0.79)
        section.left_margin = Inches(1.18)
        section.right_margin = Inches(0.59)

    shots_dir = os.path.join(BASE_DIR, "docs", "testing", "screenshots")
    build_title_page(doc)

    # 1. Цель и задачи
    add_header(doc, "1. Цель и задачи практической работы", level=1)
    add_body_p(
        doc,
        "Цель пятнадцатого дня практики (09.12.2026) — подготовить полный комплект материалов для "
        "публичной защиты программного продукта «TaskPulse v1.0.0»: широкоформатную презентацию, "
        "структурированный текст выступления на 7–10 минут, сценарий живой и резервной демонстрации, "
        "ответы на возможные вопросы комиссии и протокол репетиции защиты.",
    )
    add_bullet_p(doc, "определить логическую структуру защитного доклада и оформить презентацию на 15 слайдов;")
    add_bullet_p(doc, "подготовить текст выступления Speech.docx с пояснениями и переходами по каждому слайду;")
    add_bullet_p(doc, "составить пошаговый сценарий живой демонстрации и резервный пакет слайдов/скриншотов;")
    add_bullet_p(doc, "разработать 18 ответов на вопросы комиссии по 9 направлениям (Defense_Questions.docx);")
    add_bullet_p(doc, "провести репетицию выступления, устранить выявленные недочёты и зафиксировать всё в Git.")

    # 2. Теория
    add_theory_section(doc)

    # 3. Структура, оформление и обоснование слайдов презентации
    add_header(doc, "3. Структура презентации, оформление и обоснование слайдов (Задания 1–3)", level=1)
    add_body_p(
        doc,
        "Презентация presentation/Project_Presentation.pptx (15 слайдов, формат 16:9 — 13.333 x 7.5 in) "
        "выполнена программно на Python (python-pptx 1.0.2) и экспортирована через Microsoft PowerPoint в "
        "PDF (Project_Presentation.pdf) и 15 изображений PNG. Для оформления выбрана единая тёмная "
        "студийная палитра Dark Studio (#090D16 фон, #111827 карточки, акценты #38BDF8 и #10B981, "
        "единый рубленый шрифт Segoe UI + моноширинный Consolas для структуры и сквозная нумерация XX/15).",
    )
    slides_table = [
        ("1", "Титульный слайд", "Тема TaskPulse v1.0.0, автор, веб-превью Kanban и 3 KPI-плитки"),
        ("2", "Актуальность проекта", "3 тезиса: потеря задач, избыточность Jira, запрос на WIP + Burndown"),
        ("3", "Проблема и её решение", "Сопоставление 4 болей команды с защитными механизмами ядра"),
        ("4", "Цель и задачи", "Ключевая цель и 5 этапов цикла разработки (Дни 1–14)"),
        ("5", "Целевая аудитория", "4 роли RBAC (Administrator, Team Lead, Developer, Observer)"),
        ("6", "Функциональные возможности", "6 модулей MVP: Auth/RBAC, TP-XXX, Kanban WIP, фильтр, Worklog, CLI/Web"),
        ("7", "Используемые технологии", "Python 3.12 stdlib-first (0 runtime deps), Pytest, Ruff, CI, HTML5/JS"),
        ("8", "Архитектура приложения", "Clean Architecture + Facade DI + схема module_integration_architecture.png"),
        ("9", "Структура продукта", "Дерево каталогов и код-метрики (1 634 LOC, 87 функций, 0% дублей)"),
        ("10", "Реализация основных функций", "frozen=True, PBKDF2 100k, DomainError и кропнутая state-machine.png"),
        ("11", "Тестирование и результаты", "78/78 тестов, покрытие ветвлений 96.0%, Ruff 0, 8.42 мс / 125 КБ"),
        ("12", "Демонстрация приложения", "Живые фрагменты CLI (Burndown + ошибки) и веб-прототип GitHub Pages"),
        ("13", "Достигнутые результаты", "Релиз v1.0.0 по Git Flow, PR #2, CI, 3 руководства + скриншот Release"),
        ("14", "Перспективы развития", "Ограничения in-memory CLI и roadmap v1.1–v2.0 (FastAPI + PostgreSQL)"),
        ("15", "Заключение", "Итоговые 3 опоры качества, ссылки на GitHub/Pages и приглашение к вопросам"),
    ]
    render_styled_table(
        doc,
        ["№", "Слайд", "Обоснование содержания и визуальный состав"],
        slides_table,
        [0.45, 2.05, 4.1],
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "01_presentation_overview_day15.png"),
        "Рисунок 1 — Обзорная сетка готовой презентации TaskPulse v1.0.0 (реальный экспорт из Microsoft PowerPoint)",
        width_in=6.2,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "02_slide_architecture_day15.png"),
        "Рисунок 2 — Слайд 08 «Архитектура программного продукта» (Clean Architecture + Facade DI)",
        width_in=6.2,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "03_slide_testing_results_day15.png"),
        "Рисунок 3 — Слайд 11 «Тестирование и измеренные результаты» (78/78, 96.0% покрытие, 8.42 мс)",
        width_in=6.2,
    )

    # 4. Текст выступления и сценарий демонстрации (Задание 3 и 4)
    add_header(doc, "4. Текст выступления и сценарий демонстрации (Задания 3–4)", level=1)
    add_body_p(
        doc,
        "Полный текст доклада сохранён в presentation/Speech.docx (1 021 слово устной речи без "
        "дублирования буллетов слайдов). Для каждого из 15 слайдов заданы четыре блока: живой рассказ, "
        "технические пояснения, акценты внимания комиссии и фраза перехода. В файле "
        "presentation/Defense_Questions.docx детально расписан 5-шаговый сценарий живого показа "
        "приложения (занимает ~1 минуту на Слайде 12) и резервный вариант (Project_Presentation.pdf, "
        "15 PNG слайдов и скриншоты CLI/Web UI).",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "04_app_running_demo_day15.png"),
        "Рисунок 4 — Демонстрация работающего приложения: python -m src.main --version и 5 сценариев --demo",
        width_in=6.2,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "05_demo_scenarios_slide_day15.png"),
        "Рисунок 5 — Слайд 12 с демонстрацией пользовательских сценариев CLI, ошибок и веб-интерфейса",
        width_in=6.2,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "06_presentation_folder_day15.png"),
        "Рисунок 6 — Итоговая структура каталога presentation/ с презентацией, докладом, вопросами и backup",
        width_in=6.2,
    )

    # 5. Вопросы комиссии (Задание 5)
    add_header(doc, "5. Подготовленные вопросы комиссии и сводка ответов (Задание 5)", level=1)
    add_body_p(
        doc,
        "В документе presentation/Defense_Questions.docx подготовлены 18 вопросов с развёрнутыми "
        "техническими ответами, охватывающих все 9 тематических блоков методики:",
    )
    q_summary = [
        ("Актуальность (В1–В2)", "Сравнение ниши TaskPulse (3–10 чел.) с Jira/Trello; аргументация CLI-ядра + веб-прототипа."),
        ("Требования (В3–В4)", "FR-01..FR-12 и NFR-01..NFR-10 (MoSCoW), матрица трассируемости 16 сценариев / 20 кейсов."),
        ("Архитектура (В5–В6)", "Паттерн Фасад + DI в TaskPulseApp; иммутабельные @dataclass(frozen=True) и rollback-безопасность."),
        ("Технологии (В7–В8)", "Выбор Python 3.12 stdlib-first (0 runtime-зависимостей); связка pytest-cov + Ruff C901 + CI."),
        ("База данных (В9–В10)", "Честное пояснение in-memory словарей в v1.0.0 и схема переноса в PostgreSQL 16 (docker-compose.yml)."),
        ("Безопасность (В11–В12)", "PBKDF2-HMAC-SHA256 (100k), secrets.compare_digest, TTL-токены, защита от bool/NaN/Inf/ReDoS."),
        ("Тестирование (В13–В14)", "Ветвленное покрытие 96.0% (78 тестов), 9 реально найденных и закрытых дефектов BUG-001..009."),
        ("Ограничения (В15–В16)", "Границы консольной v1.0.0; причины размещения на GitHub Pages только статического прототипа Web UI."),
        ("Перспективы и Git (В17–В18)", "Дорожная карта v1.1.0 FastAPI + PostgreSQL + связка Web UI; процесс Git Flow (PR #2, тег v1.0.0)."),
    ]
    render_styled_table(
        doc,
        ["Направление", "Ключевая аргументация подготовленных ответов"],
        q_summary,
        [1.75, 4.85],
    )

    # 6. Репетиция защиты и устранение недочётов (Задание 6)
    add_header(doc, "6. Результаты репетиции защиты и исправленные недочёты (Задание 6)", level=1)
    add_body_p(
        doc,
        "После сборки презентации и текста доклада проведена самостоятельная репетиция защиты с "
        "засечкой хронометра и детальным визуальным просмотром всех 15 слайдов, экспортированных "
        "через Microsoft PowerPoint. Первый прогон занял 9 минут 15 секунд, при этом выявились три "
        "конкретных визуально-компоновочных недочёта слайдов; после их исправления повторный прогон "
        "занял 8 минут 25 секунд (7 мин 25 сек речь из 1 021 слова + ~1 мин живое CLI-демо), что "
        "уверенно укладывается в норматив 7–10 минут.",
    )
    rehearsal_fixes = [
        ("Слайд 9: перенос комментариев", "Длинные #-пояснения в дереве при 12 pt перенеслись на новые строки, нарушив выравнивание.", "Уменьшен шрифт моноширинного блока до 10.5 pt, расширена рамка до 6.65\", выровнены столбцы.", "Исправлено"),
        ("Слайд 10: мелкая схема состояний", "Широкие пустые белые поля вокруг state-machine.png сильно уменьшили блоки статусов.", "Добавлена функция crop_uniform_margins(), обрезавшая поля перед вставкой (диаграмма выросла вдвое).", "Исправлено"),
        ("Слайды 1 и 12: поля и мелкий CLI", "На Слайде 1 пустовала вертикальная рамка превью; на Слайде 12 60-строчный терминал сжался мелко.", "На Слайд 1 под превью добавлены 3 KPI-плитки; на Слайде 12 сделан крупный сфокусированный срез + ошибки.", "Исправлено"),
    ]
    render_styled_table(
        doc,
        ["Выявленный недочёт", "Проявление при репетиции", "Принятое исправление и повторный результат", "Статус"],
        rehearsal_fixes,
        [1.45, 2.0, 2.25, 0.9],
        highlight_col=3,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "07_rehearsal_and_tests_day15.png"),
        "Рисунок 7 — Протокол репетиции (время 8 мин 25 сек), исправления слайдов и контрольный прогон CI",
        width_in=6.2,
    )

    # 7. Контрольные вопросы (1-8)
    add_header(doc, "7. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Какие основные этапы включает защита программного проекта?",
            "Вступительное представление темы, обоснование актуальности и проблематики, формулировка цели "
            "и задач, краткий обзор архитектуры/технологий и результатов тестирования, живая демонстрация "
            "работающего ПО, выводы с перспективами развития и ответы на вопросы комиссии.",
        ),
        (
            "2. Почему презентация не должна полностью дублировать текст выступления?",
            "Если слайд перегружен абзацами дословной речи, слушатели читают экран вместо того, чтобы "
            "слушать докладчика, а выступление превращается в чтение текста. На слайде оставляют тезисы, "
            "цифры и схемы, а объяснение связей и аргументацию дают голосом.",
        ),
        (
            "3. Какие сведения необходимо включать в описание архитектуры?",
            "Стиль/паттерн (Clean Architecture, Фасад + DI), состав слоёв и модулей, границы их "
            "ответственности, направление зависимостей, контракты обмена данными (frozen dataclasses, "
            "DomainError) и визуальную схему интеграции компонентов.",
        ),
        (
            "4. Как правильно демонстрировать функциональность приложения?",
            "Заранее подготовить чистый терминал и скрипт данных, показать 2–3 сквозных сценария "
            "(штатный путь и обработку ошибочного ввода/нарушения ограничений), чётко комментировать "
            "каждый шаг и итоговый результат без хаотичного перебора меню.",
        ),
        (
            "5. Почему важно заранее подготовить резервный вариант демонстрации?",
            "Во время защиты может пропасть интернет (не откроется GitHub Pages), возникнуть конфликт "
            "шрифтов PowerPoint или сбой проектора/окружения. Экспорт презентации в PDF и заранее снятые "
            "скриншоты гарантируют, что защита не сорвётся.",
        ),
        (
            "6. Как аргументировать выбор технологий?",
            "Через конкретные требования задачи, ограничения и компромиссы: например, stdlib-first на "
            "Python 3.12 выбрана для нулевых runtime-зависимостей и мгновенного старта ядра, pytest-cov — "
            "для контроля ветвлений (96.0%), а Ruff C901 — для ограничения сложности методов.",
        ),
        (
            "7. Как правильно отвечать на вопросы о недостатках проекта?",
            "Не оправдываться и не выдумывать несуществующий функционал: честно признать текущую "
            "границу MVP (например, in-memory хранение CLI-сеанса в v1.0.0), объяснить инженерную "
            "причину приоритизации и показать подготовленный механизм расширения в коде (docker-compose.yml, routes.py).",
        ),
        (
            "8. Какие критерии позволяют оценить качество технической презентации?",
            "Логика повествования, единство визуального стиля и читаемость шрифтов/схем с дистанции, "
            "отсутствие перегрузки текстом, соответствие всех цифр реальному коду и наличие живых "
            "артефактов (архитектурных диаграмм и скриншотов работы приложения).",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 8. Итоговый вывод
    add_header(doc, "8. Итоговые выводы", level=1)
    add_body_p(
        doc,
        "К завершению пятнадцатого дня практики подготовлен полный защитный пакет программного проекта "
        "«TaskPulse v1.0.0»: широкоформатная презентация на 15 слайдов с PDF- и PNG-резервом из PowerPoint "
        "(presentation/Project_Presentation.pptx), выверенный доклад на 8 мин 25 сек (presentation/Speech.docx), "
        "сценарий демонстрации и 18 аргументированных ответов на вопросы комиссии (presentation/Defense_Questions.docx).",
    )
    add_body_p(
        doc,
        "Репетиционный прогон и аудит слайдов позволили выявить и устранить три недочёта компоновки "
        "(переносы в дереве, мелкий масштаб графа состояний и размер консольного вывода). Контрольные "
        "проверки подтвердили полную готовность кода (ruff check: All checks passed!, pytest: 78 passed).",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-15-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет Дня 15 сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День15_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day15_report()
