"""
Генератор официального отчета по практике: День 14.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Разработка пользовательской документации и инструкции по установке программного продукта».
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
    r_b.font.size = Pt(10.5)
    r_b.font.color.rgb = RGBColor(30, 41, 59)
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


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
                if any(k in val for k in ("Выполнено", "Пройден", "Исправлено", "Актуален")):
                    r.font.color.rgb = RGBColor(16, 125, 85)
                elif "Уточн" in val:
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
        "День 14. Разработка пользовательской документации\n"
        "и инструкции по установке программного продукта\n\n"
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
        "Программная документация объединяет текстовые и графические материалы, обеспечивающие "
        "внедрение, эксплуатацию, администрирование и сопровождение программного продукта. По "
        "назначению её делят на пользовательскую (руководство пользователя, справки, FAQ, гайды "
        "быстрого старта для конечных операторов) и техническую (архитектурные спецификации, "
        "инструкции по установке и развёртыванию, описание API, справочники ошибок для инженеров "
        "и системных администраторов).",
    )
    add_body_p(
        doc,
        "Качественное руководство пользователя содержит: назначение и область применения продукта, "
        "перечень возможностей, описание интерфейса и ролей доступа, пошаговые пользовательские "
        "сценарии с ожидаемыми результатами и скриншотами, известные ограничения и рекомендации по "
        "эксплуатации. Инструкция по установке и настройке фокусируется на воспроизводимом "
        "развёртывании: аппаратных и программных требованиях, версии ОС и зависимостей, получении "
        "исходного кода, настройке конфигурационных файлов (.env) и БД, проверке установки, порядке "
        "обновления и корректного удаления.",
    )
    add_body_p(
        doc,
        "При оформлении технической документации (включая подходы ГОСТ 19 / РД 50-34 и практику "
        "Docs-as-Code в Markdown) важно соблюдать единую терминологию, избегать двусмысленностей, "
        "выносить команды в воспроизводимые блоки, явно отделять ожидаемый вывод от действий "
        "оператора и включать раздел устранения типовых сбоев (причина -> признаки -> диагностика -> "
        "пошаговое решение). Чтобы документация не устаревала и не вводила пользователей в "
        "заблуждение, её обновляют синхронно с релизом кода в том же репозитории и проверяют "
        "в изолированной чистой среде.",
    )


def build_day14_report():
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
        "Цель четырнадцатого дня производственной практики (08.12.2026) — разработать полный "
        "комплект актуальной пользовательской и установочной документации для проекта «TaskPulse "
        "v1.0.0» так, чтобы сторонний пользователь или администратор мог самостоятельно "
        "установить, настроить, запустить и освоить основные операции без устных пояснений автора.",
    )
    add_bullet_p(doc, "провести анализ целевой аудитории, ролей доступа (RBAC) и стартовых требований к операторам;")
    add_bullet_p(doc, "создать руководство пользователя docs/USER_GUIDE.md с описанием функций, 3+ сценариями и 5+ скриншотами;")
    add_bullet_p(doc, "подготовить инструкцию по установке и настройке docs/INSTALLATION_GUIDE.md с точным стеком и версиями зависимостей;")
    add_bullet_p(doc, "задокументировать не менее 5 реальных ошибок и способов диагностики в docs/TROUBLESHOOTING.md;")
    add_bullet_p(doc, "обновить README.md в корне репозитория и провести практическую проверку всех инструкций в чистой среде .venv.")

    # 2. Теория
    add_theory_section(doc)

    # 3. Краткое описание проекта
    add_header(doc, "3. Краткое описание программного продукта «TaskPulse»", level=1)
    add_body_p(
        doc,
        "«TaskPulse» (версия v1.0.0) — легковесная система контроля задач и Kanban-аналитики для "
        "команд разработки на Python >= 3.11 (проверено на 3.12.10). Приложение построено по "
        "принципам Clean Architecture и Contract-First: содержит доменные иммутабельные контракты "
        "(src/domain/), модуль аутентификации PBKDF2-HMAC-SHA256 и 4-ролевого доступа RBAC "
        "(src/modules/auth/), движок Kanban с контролем WIP-лимитов (src/modules/tasks/), сервис "
        "учёта времени Worklog и расчёта Burndown-отчёта (src/modules/time_tracking/), единую точку "
        "входа CLI src/main.py (--version, --demo, --interactive) и интерактивный статический "
        "веб-прототип на GitHub Pages.",
    )

    # 4. Задание 1. Целевая аудитория
    add_header(doc, "4. Анализ целевой аудитории (Задание 1)", level=1)
    add_body_p(
        doc,
        "Целевая аудитория проекта зафиксирована в первом разделе docs/USER_GUIDE.md и охватывает "
        "небольшие команды разработчиков, студенческие проектные группы и QA-инженеров (3–10 человек). "
        "Базовый требуемый уровень — уверенная работа с терминалом (PowerShell/bash) и понимание "
        "базовых понятий Kanban (бэклог, статусы, WIP-лимит, оценка трудоёмкости в часах).",
    )
    audience_rows = [
        ("Administrator", "Продвинутый / системный", "Первичное развёртывание, настройка окружения и учётных записей", "Полный доступ (в т. ч. управление пользователями, задачами, WIP и аудитом)"),
        ("Team Lead", "Уверенный пользователь", "Планирование спринта, распределение карточек, контроль WIP и Burndown", "Создание/назначение задач, переводы статусов, настройка WIP, Worklog, отчёты"),
        ("Developer", "Технический специалист", "Ведение своих задач по потоку Kanban и фиксация трудозатрат", "Создание тикетов, переводы статусов (BACKLOG -> DONE), списание времени"),
        ("Observer", "Базовый (заказчик / стажёр)", "Прозрачный мониторинг хода спринта без вмешательства в доску", "Только чтение доски и аналитики (изменение данных блокируется RBAC)"),
    ]
    render_styled_table(
        doc,
        ["Роль RBAC", "Уровень подготовки", "Основные решаемые задачи", "Разрешённые операции"],
        audience_rows,
        [1.15, 1.35, 2.0, 2.1],
    )

    # 5. Структура docs и Задание 2. Руководство пользователя
    add_header(doc, "5. Структура каталога docs и руководство пользователя (Задание 2)", level=1)
    add_body_p(
        doc,
        "В соответствии с требованиями к структуре проекта в каталоге docs/ размещены три новых "
        "нормативных документа: docs/USER_GUIDE.md, docs/INSTALLATION_GUIDE.md и docs/TROUBLESHOOTING.md. "
        "Фактический состав каталога зафиксирован на рисунке 1.",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "01_docs_structure_day14.png"),
        "Рисунок 1 — Структура каталога docs/ с руководством пользователя, инструкцией по установке и справочником ошибок",
        width_in=6.2,
    )
    add_body_p(
        doc,
        "В документе docs/USER_GUIDE.md последовательно изложены: назначение программы, режимы "
        "запуска (--version, --demo, --interactive), таблица всех 7 команд главного меню (1.Доска, "
        "2.Создать, 3.Статус, 4.Время, 5.Burndown, 6.Вход, 0.Выход), порядок авторизации под "
        "встроенной учёткой администратора (admin / admin12345) и смены пользователя, 4 пошаговых "
        "сценария работы (включая негативные проверки и веб-прототип), 5 скриншотов интерфейса с "
        "пояснениями, ограничения консольной версии v1.0.0 (хранение сеанса in-memory и фиксированный "
        "граф переходов) и рекомендации оператору.",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "02_user_guide_and_cli_start_day14.png"),
        "Рисунок 2 — Фрагмент docs/USER_GUIDE.md, проверка версии --version и стартовое меню --interactive",
        width_in=6.2,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "03_cli_scenarios_1_2_day14.png"),
        "Рисунок 3 — Выполнение пользовательских сценариев 1 и 2: создание TP-101, доска Kanban, списание 90 мин и Burndown",
        width_in=6.2,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "04_cli_scenario_3_errors_day14.png"),
        "Рисунок 4 — Выполнение сценария 3: штатная обработка ошибок перехода статусов, некорректного ввода и входа",
        width_in=6.2,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "05_app_demo_and_web_ui_day14.png"),
        "Рисунок 5 — Работающее приложение в автоматическом демонстрационном режиме (python -m src.main --demo)",
        width_in=6.2,
    )

    # 6. Задание 3. Инструкция по установке и Задание 5. README.md
    add_header(doc, "6. Инструкция по установке (docs/INSTALLATION_GUIDE.md) и обновление README.md (Задания 3, 5)", level=1)
    add_body_p(
        doc,
        "В документе docs/INSTALLATION_GUIDE.md строго под фактический стек проекта зафиксированы: "
        "поддерживаемые ОС (Windows 10/11, Linux Ubuntu 22.04+/Debian 12+, macOS 13+), минимальная "
        "версия Python >= 3.11 (проверено на 3.12.10), нулевые внешние runtime-зависимости ядра src/, "
        "таблица реальных версий инструментов из requirements-dev.txt (pytest >= 9.0.0, pytest-cov >= 7.0.0, "
        "ruff >= 0.15.0, python-docx >= 1.2.0, pillow >= 12.0.0), настройка .venv, переменные окружения "
        "config/settings.py и config/.env.example, пояснение статуса БД и docker-compose.yml, команды "
        "запуска, проверки, обновления по Git и безопасного удаления каталога.",
    )
    add_body_p(
        doc,
        "Одновременно обновлён корневой файл README.md: добавлен выделенный раздел «Технологический стек "
        "и системные требования» с версией v1.0.0, прямые ссылки в навигационной шапке, блоке быстрого "
        "старта и таблице документации на USER_GUIDE.md, INSTALLATION_GUIDE.md и TROUBLESHOOTING.md, а "
        "также обновлено дерево проекта и хронология практики (Дни 1–14).",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "07_readme_and_guides_preview_day14.png"),
        "Рисунок 6 — Обновлённый README.md (стек, системные требования, ссылки) и начало docs/INSTALLATION_GUIDE.md",
        width_in=6.2,
    )

    # 7. Задание 4. Документирование ошибок
    add_header(doc, "7. Типичные ошибки и способы их устранения (Задание 4)", level=1)
    add_body_p(
        doc,
        "В файле docs/TROUBLESHOOTING.md описаны 6 реальных сбоев, непосредственно связанных с "
        "архитектурой, CLI и развёртыванием TaskPulse (с указанием причины, признаков, команд диагностики "
        "и пошагового решения):",
    )
    err_rows = [
        ("1. ModuleNotFoundError: No module named 'src'", "Прямой запуск python src/main.py вместо модульного -m", "Переход в корень проекта и запуск через python -m src.main ..."),
        ("2. Не найдены команды pytest / ruff", "Не активирован .venv или не установлены пакеты разработки", "Активация .venv (Set-ExecutionPolicy) и pip install -r requirements-dev.txt"),
        ("3. Ошибки AUTHENTICATION_ERROR / PERMISSION_DENIED", "Неверный логин/пароль или попытка записи под ролью Observer", "Проверка префикса [Сеанс: ...] и вход через пункт 6 под admin / admin12345"),
        ("4. Отклонение перевода (INVALID_STATUS_TRANSITION / WIP)", "Пропуск этапа Kanban или переполнение лимита колонки (3 / 2)", "Проверка доски (1.Доска) и последовательный перевод по подсказкам CLI"),
        ("5. Ошибки ввода (VALIDATION_ERROR / STATE_CONFLICT)", "Неверный формат минут/часов или списание времени на DONE", "Ввод часов (0.02..1000) при создании, целых минут (1..1440) в Worklog"),
        ("6. Блокировка журнала application.log (STORAGE_ERROR)", "Нештатный выход, защищённый каталог или зависший процесс", "Выход пунктом 0 (close_logging), перенос или переопределение LOG_FILE"),
    ]
    render_styled_table(
        doc,
        ["Проблема", "Основная причина", "Способ устранения"],
        err_rows,
        [2.05, 2.2, 2.35],
    )

    # 8. Задание 6. Проверка документации
    add_header(doc, "8. Результаты проверки документации на практике (Задание 6)", level=1)
    add_body_p(
        doc,
        "Для объективной проверки качества инструкций все шаги INSTALLATION_GUIDE.md и 3 пользовательских "
        "сценария из USER_GUIDE.md были последовательно выполнены в изолированной временной директории "
        "со свежим виртуальным окружением .venv. Прогон подтвердил работоспособность «голого» запуска "
        "python -m src.main --version без внешних библиотек, чистую установку requirements-dev.txt, "
        "прохождение ruff (0 ошибок) и pytest (78 passed за 7.45 с) и точное исполнение сценариев CLI.",
    )
    verify_rows = [
        ("Клонирование и создание чистого .venv", "Выполнено по шагам INSTALLATION_GUIDE.md (rc=0)", "Пройден"),
        ("Автономный запуск --version без pip install", "Вывод: TaskPulse v1.0.0 (development), rc=0", "Пройден"),
        ("Установка зависимостей, ruff и pytest в .venv", "pip rc=0; Ruff All checks passed; 78 passed за 7.45s", "Пройден"),
        ("Прогон 3 сценариев USER_GUIDE.md в живом CLI", "Выполнены без traceback; выявлено 2 мелких расхождения формулировок", "Исправлено"),
        ("Проверка удаления приложения в Windows", "shutil.rmtree без сброса read-only в .git/objects получил WinError 5 -> проверен и уточнён флаг Remove-Item -Recurse -Force", "Исправлено"),
    ]
    render_styled_table(
        doc,
        ["Этап проверки", "Зафиксированный результат", "Итог"],
        verify_rows,
        [2.1, 3.5, 1.0],
        highlight_col=2,
    )
    add_callout(
        doc,
        "Что именно было уточнено после практической проверки в чистой среде:\n"
        "1) В docs/USER_GUIDE.md и docs/TROUBLESHOOTING.md текст ошибки входа при неизвестном логине "
        "приведён к точному выводу программы («Пользователь с указанным логином не найден.» вместо "
        "обобщённого сообщения), а в Сценарии 3 уточнён запрос комментария перед отсечкой -15 минут.\n"
        "2) В docs/INSTALLATION_GUIDE.md явно обоснована необходимость флага -Force у Remove-Item "
        "в Windows PowerShell из-за атрибута «Только чтение» у внутренних объектов .git/objects/.",
        title="Обнаруженные и исправленные неточности документации",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "06_clean_install_venv_day14.png"),
        "Рисунок 7 — Протокол независимой проверки установки, тестов и удаления в чистом окружении .venv",
        width_in=6.2,
    )

    # 9. Контрольные вопросы (1-8)
    add_header(doc, "9. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Для чего необходима пользовательская документация?",
            "Она снижает порог входа в программный продукт, позволяет конечным пользователям освоить "
            "интерфейс, роли доступа, типовые сценарии и ограничения программы самостоятельно без "
            "постоянных консультаций с разработчиком, а также уменьшает количество ошибок ввода.",
        ),
        (
            "2. Чем руководство пользователя отличается от инструкции по установке?",
            "Инструкция по установке решает задачу первичного развёртывания (системные требования, "
            "получение кода, настройка .venv и .env, проверка запуска, обновление и удаление) для "
            "администратора или инженера. Руководство пользователя описывает работу уже запущенной "
            "программы: интерфейс, роли, функции и пошаговые бизнес-сценарии.",
        ),
        (
            "3. Какие сведения должны содержаться в системных требованиях?",
            "Поддерживаемые операционные системы и их версии, минимальная версия интерпретатора/платформы "
            "(в TaskPulse — Python >= 3.11), требования к CPU, оперативной памяти (RAM) и свободному "
            "месту на диске, обязательные зависимости с версиями и требования к сети.",
        ),
        (
            "4. Почему документация должна соответствовать фактической версии программы?",
            "Чтобы описанные флаги CLI, названия пунктов меню, пути к файлам и тексты ошибок совпадали "
            "с реальным поведением установленной сборки (v1.0.0) и пользователь не упирался в нерабочие "
            "инструкции (например, вымышленную БД, если в v1.0.0 используется in-memory сессия).",
        ),
        (
            "5. Для чего используется файл README.md?",
            "README.md — главная визитная карточка и отправная точка репозитория на GitHub: за 1–2 "
            "минуты даёт общее представление о проекте, технологическом стеке, системных требованиях, "
            "структуре каталогов, быстром запуске и ссылках на подробные руководства.",
        ),
        (
            "6. Какие сведения необходимо включать в описание ошибки?",
            "Точное наименование/код ошибки, возможную первопричину, наблюдаемые признаки в консоли "
            "или логах, команды быстрой диагностики и воспроизводимый пошаговый алгоритм устранения.",
        ),
        (
            "7. Почему важно проверять инструкцию на другом компьютере?",
            "На машине автора уже установлены скрытые зависимости, настроены переменные среды, пути "
            "в PATH и локальные привычки запуска. Изолированная чистая среда (другой ПК или новый .venv) "
            "мгновенно выявляет забытые шаги, неверные пути и системные особенности вроде атрибутов WinError 5.",
        ),
        (
            "8. Какие последствия могут возникнуть из-за устаревшей документации?",
            "Срывы установки и развёртывания, неверная интерпретация ограничений продукта, массовые "
            "ложные баг-репорты от пользователей, рост нагрузки на техподдержку и утрата доверия к проекту.",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 10. Итоговые выводы
    add_header(doc, "10. Выводы по выполненной работе", level=1)
    add_body_p(
        doc,
        "В ходе четырнадцатого дня практики сформирован полный, взаимосогласованный и проверенный на "
        "практике комплект документации к релизу TaskPulse v1.0.0: руководство пользователя с разбором "
        "целевой аудитории, ролей RBAC и 5+ скриншотами (docs/USER_GUIDE.md), руководство по "
        "установке и сопровождению (docs/INSTALLATION_GUIDE.md), справочник устранения 6 типовых "
        "ошибок (docs/TROUBLESHOOTING.md) и обновлённая стартовая страница README.md.",
    )
    add_body_p(
        doc,
        "Изолированная проверка в чистом окружении .venv подтвердила корректность шагов установки "
        "(Ruff 0 ошибок, Pytest 78 passed) и позволила заранее выявить и устранить две реальные "
        "неточности (сообщение авторизации в Сценарии 3 и нюанс удаления `.git/objects` с флагом "
        "`-Force` в Windows). Все материалы готовы к передаче репозитория и подготовке к финальной защите.",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-14-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет Дня 14 сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День14_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day14_report()
