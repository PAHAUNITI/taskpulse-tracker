"""
Генератор официального отчета по практике: День 6.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Отладка программного обеспечения, поиск и устранение ошибок, организация логирования».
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
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)


def set_cell_margins(cell, top=85, bottom=85, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1"):
    tblPr = table._tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), color)
        tblBorders.append(border)
    tblPr.append(tblBorders)


def add_header(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.bold = True
    if level == 1:
        run.font.size = Pt(15)
        run.font.color.rgb = RGBColor(15, 23, 42)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    elif level == 2:
        run.font.size = Pt(13.5)
        run.font.color.rgb = RGBColor(30, 41, 59)
    else:
        run.font.size = Pt(12.5)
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
        r_prefix.font.name = 'Times New Roman'
        r_prefix.font.size = Pt(12)
        r_prefix.bold = True

    r_text = p.add_run(text)
    r_text.font.name = 'Times New Roman'
    r_text.font.size = Pt(12)
    return p


def add_callout(doc, text, title=""):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="94A3B8")
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, "F1F5F9")
    set_cell_margins(cell, top=110, bottom=110, left=160, right=160)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(2)
    if title:
        r_t = p.add_run(f"{title}\n")
        r_t.font.name = 'Times New Roman'
        r_t.font.size = Pt(11.5)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(15, 23, 42)
    r_b = p.add_run(text)
    r_b.font.name = 'Times New Roman'
    r_b.font.size = Pt(11)
    r_b.font.color.rgb = RGBColor(30, 41, 59)
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def add_code_box(doc, code_str, caption):
    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r_cap = p_cap.add_run(caption)
    r_cap.font.name = 'Times New Roman'
    r_cap.font.size = Pt(10.5)
    r_cap.italic = True

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="94A3B8")
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, "0F172A")
    set_cell_margins(cell, top=120, bottom=120, left=150, right=150)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.space_after = Pt(0)
    r_c = p.add_run(code_str.strip())
    r_c.font.name = 'Consolas'
    r_c.font.size = Pt(8.8)
    r_c.font.color.rgb = RGBColor(226, 232, 240)

    p_post = doc.add_paragraph()
    p_post.paragraph_format.space_after = Pt(4)


def add_image_box(doc, img_path, caption, width_in=5.8):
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
    r_cap.font.name = 'Times New Roman'
    r_cap.font.size = Pt(10.5)
    r_cap.italic = True


def render_styled_table(doc, headers, rows_data, col_widths_in, highlight_last_col=False):
    table = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color="94A3B8")

    for idx, title in enumerate(headers):
        cell = table.rows[0].cells[idx]
        set_cell_background(cell, "1E293B")
        set_cell_margins(cell, 95, 95, 100, 100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(title)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10.0)
        r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)

    for row_idx, row_vals in enumerate(rows_data, start=1):
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate(row_vals):
            cell = table.rows[row_idx].cells[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 75, 75, 95, 95)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(9.5)
            if col_idx == 0:
                r.bold = True
            if highlight_last_col and col_idx == len(headers) - 1:
                r.bold = True
                if any(ok in val for ok in ("Устранена", "Исправлено", "Пройден", "100%")):
                    r.font.color.rgb = RGBColor(16, 125, 85)

    for row in table.rows:
        for idx, width_val in enumerate(col_widths_in):
            row.cells[idx].width = Inches(width_val)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def render_bug_passport_table(doc, bug_rows):
    """Оформляет таблицу паспорта исправленной ошибки в формате ТЗ (Параметр | Описание)."""
    render_styled_table(
        doc,
        ["Параметр", "Описание"],
        bug_rows,
        [1.8, 4.9],
        highlight_last_col=True,
    )


def build_title_page(doc):
    title_p1 = doc.add_paragraph()
    title_p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = title_p1.add_run(
        "ДЕПАРТАМЕНТ ОБРАЗОВАНИЯ И НАУКИ\n"
        "ГОСУДАРСТВЕННОЕ БЮДЖЕТНОЕ ПРОФЕССИОНАЛЬНОЕ ОБРАЗОВАТЕЛЬНОЕ УЧРЕЖДЕНИЕ\n\n\n"
    )
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(11)
    r1.bold = True

    title_p2 = doc.add_paragraph()
    title_p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = title_p2.add_run("ОТЧЕТ ПО ПРАКТИЧЕСКОЙ РАБОТЕ\n")
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(16)
    r2.bold = True

    r2_sub = title_p2.add_run(
        "День 6. Отладка программного обеспечения, поиск и устранение ошибок, организация логирования\n\n"
    )
    r2_sub.font.name = 'Times New Roman'
    r2_sub.font.size = Pt(13)
    r2_sub.bold = True

    title_theme = doc.add_paragraph()
    title_theme.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_theme_lbl = title_theme.add_run("Тема индивидуального программного проекта:\n")
    r_theme_lbl.font.name = 'Times New Roman'
    r_theme_lbl.font.size = Pt(12)
    r_theme_val = title_theme.add_run(
        "«Система контроля и распределения задач для командной разработки\n"
        "(Lightweight Issue Tracker / Kanban) — TaskPulse»\n\n\n\n"
    )
    r_theme_val.font.name = 'Times New Roman'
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
    r_meta.font.name = 'Times New Roman'
    r_meta.font.size = Pt(12)

    p_city = doc.add_paragraph()
    p_city.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_city = p_city.add_run("2026 г.")
    r_city.font.name = 'Times New Roman'
    r_city.font.size = Pt(12)

    doc.add_page_break()


def build_day6_report():
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.79)
        section.bottom_margin = Inches(0.79)
        section.left_margin = Inches(1.18)
        section.right_margin = Inches(0.59)

    print("[*] Формирование титульного листа Дня 6...")
    build_title_page(doc)

    # 1. Тема и цель работы
    add_header(doc, "1. Тема и цель работы", level=1)
    add_body_p(
        doc,
        "Исследование ошибок программного обеспечения, применение инструментов отладки и разработка "
        "системы логирования в программном комплексе «TaskPulse» (DevFlow Tracker).",
        bold_prefix="Тема дня: ",
    )
    add_body_p(
        doc,
        "Получить практические навыки поиска, анализа и устранения ошибок программного обеспечения. "
        "Освоить инструменты отладки (Python Debugger pdb), научиться устанавливать точки останова, "
        "анализировать значения переменных и стек вызовов, а также организовать централизованную "
        "регистрацию событий приложения в файл application.log с исключением утечки конфиденциальных данных.",
        bold_prefix="Цель работы: ",
    )

    # 2. Этап 1. Классификация ошибок ПО
    add_header(doc, "2. Классификация ошибок программного обеспечения", level=1)
    add_body_p(
        doc,
        "Перед проведением аудита собственной кодовой базы изучены шесть фундаментальных категорий "
        "программных дефектов, возникающих на этапах написания, интеграции и эксплуатации ПО. "
        "Систематизированная сравнительная характеристика представлена в таблице ниже.",
    )
    cat_headers = [
        "Категория ошибки",
        "Определение",
        "Пример возникновения",
        "Последствия",
        "Способ обнаружения",
        "Способ устранения",
    ]
    cat_rows = [
        (
            "Синтаксические ошибки",
            "Нарушение грамматических правил языка программирования.",
            "Пропущено двоеточие в определении функции или незакрыта скобка в main.py.",
            "Программа не компилируется и не запускается (SyntaxError).",
            "Парсер Python до старта, подсветка IDE, линтер.",
            "Исправить синтаксис по сообщению о строке.",
        ),
        (
            "Ошибки времени выполнения (Runtime Errors)",
            "Сбои, возникающие непосредственно во время исполнения кода.",
            "Деление на ноль, конвертация float('nan') в int или обращение .lower() к None.",
            "Аварийное завершение процесса или отказ текущего сценария.",
            "Отладчик (pdb), трассировка стека, автотесты с граничными значениями.",
            "Проверять типы/границы до операции, использовать try/except.",
        ),
        (
            "Логические ошибки",
            "Программа работает без сбоев, но выдает неверный по смыслу результат.",
            "В calculate_sprint_burndown() процент закрытия скоупа считался по трате часов, а не по статусу DONE.",
            "Искажение отчетов, принятие ошибочных управленческих решений.",
            "Пошаговая отладка, сверка формул с бизнес-логикой, модульные тесты.",
            "Переписать алгоритм под правильную модель и покрыть тестами.",
        ),
        (
            "Ошибки интеграции",
            "Нарушения согласованного взаимодействия между отдельными модулями.",
            "TaskPulseApp.assign_ticket() принимал несуществующий assignee_id без сверки с AuthService.",
            "Нарушение целостности связей, «битые» ссылки между сущностями.",
            "Сквозные интеграционные тесты, Call Stack анализ при отладке.",
            "Внедрить проверку контрактов и валидацию связей на уровне фасада.",
        ),
        (
            "Ошибки обработки данных",
            "Некорректный разбор, нормализация или валидация входных/выходных данных.",
            "Пробелы в логине (' pavel_dev ') создавали дублирующий аккаунт, а пробельный пароль проходил длину >= 6.",
            "Дубликаты записей, невозможный вход, порча состояния хранилища.",
            "Негативное и фаззинг-тестирование на пробелах, регистре и спецсимволах.",
            "Внедрить строгую нормализацию (.strip(), .lower()) и санитизацию ввода.",
        ),
        (
            "Ошибки производительности",
            "Чрезмерное потребление CPU, памяти или деградация времени отклика.",
            "Последовательное пересчитывание хэшей с избыточным числом раундов при массовых запросах или N+1 выборки.",
            "Зависание интерфейса, таймауты, исчерпание ОЗУ (OOM).",
            "Профилировщик (cProfile), замеры времени тестов и нагрузки.",
            "Оптимизировать алгоритмы, настроить индексы, кэширование и параметры конфига.",
        ),
    ]
    render_styled_table(doc, cat_headers, cat_rows, [1.0, 1.15, 1.25, 1.1, 1.1, 1.1])

    # 3. Этап 2. Первичный анализ приложения и выявленные ошибки
    add_header(doc, "3. Результаты первичного анализа приложения (аудит Дня 6)", level=1)
    add_body_p(
        doc,
        "В ходе первичного стресс-анализа интегрированной версии TaskPulse (после Дня 5) были проверены "
        "граничные входные значения, стыки между модулями Auth, Tasks, TimeTracking и полнота диагностики "
        "консольного запуска. По итогам аудита зафиксированы 5 реальных недочетов (плюс отмечены "
        "искусственно смоделированные в тестовой среде ситуации для проверки устойчивости):",
    )
    audit_headers = ["ID", "Модуль / Стык", "Суть обнаруженной проблемы", "Категория", "Источник"]
    audit_rows = [
        (
            "BUG-001",
            "AuthService и security.py",
            "Отсутствует .strip()/.lower() при регистрации и входе, не проверяется уникальность email, пароль из одних пробелов ('      ') проходит длину >= 6.",
            "Обработка данных",
            "Реальная ошибка в коде Дня 5",
        ),
        (
            "BUG-002",
            "tasks/validation.py, contracts.py, filter_tasks",
            "Пропуск float('nan'), float('inf'), bool (True) и субминутной оценки (0.001 ч -> 0 мин); при передаче description=None падает filter_tasks() (AttributeError).",
            "Runtime / Данные",
            "Реальная + модель None в тесте",
        ),
        (
            "BUG-003",
            "time_tracking/analytics.py и service.py",
            "completion_rate рассчитывался как spent_hours / planned_hours (показывал 100% при 0 задач в DONE); не отсекался capacity_hours < 0 и bool в duration_minutes.",
            "Логическая ошибка",
            "Реальная ошибка в формуле",
        ),
        (
            "BUG-004",
            "src/app.py и src/main.py",
            "assign_ticket() позволял привязать задачу к несуществующему пользователю без проверки в AuthService; CLI не ловил OverflowError/TypeError.",
            "Интеграция / Runtime",
            "Реальный стык Auth и Tasks",
        ),
        (
            "BUG-005",
            "Система в целом",
            "Отсутствовал механизм логирования событий в application.log и фильтр защиты от записи паролей и 48-символьных токенов сессии.",
            "Эксплуатация / Безопасность",
            "Реальный пробел архитектуры + тест утечки",
        ),
    ]
    render_styled_table(doc, audit_headers, audit_rows, [0.75, 1.35, 2.3, 1.05, 1.25])

    # 4. Этап 3. Инструменты отладки и скриншоты pdb
    add_header(doc, "4. Практическое применение инструментов отладки (Python Debugger pdb)", level=1)
    add_body_p(
        doc,
        "Для подтверждения условий возникновения проблем и трассировки значений переменных в реальном "
        "времени использован встроенный отладчик Python Debugger (python -m pdb). В разных частях "
        "приложения были установлены 4 точки останова: (1) src/modules/auth/service.py:87, "
        "(2) src/modules/tasks/validation.py:16, (3) src/app.py:139 и (4) src/modules/time_tracking/analytics.py:52. "
        "В процессе пошагового разбора применялись команды просмотра списка точек (b), продолжения (c), "
        "вывода переменных (p), анализа стека вызовов (w), шага с обходом (n / Step Over) и шага с заходом "
        "внутрь функции (s / Step Into).",
    )
    pdb_img1 = os.path.join(BASE_DIR, "docs", "diagrams", "pdb_debug_part1_day6.png")
    add_image_box(
        doc,
        pdb_img1,
        "Рисунок 1 — Отладка в pdb (Breakpoints 1–2): фиксация пробельного логина, дубля email и обнуления 0.001 ч в 0 мин",
        width_in=5.8,
    )
    pdb_img2 = os.path.join(BASE_DIR, "docs", "diagrams", "pdb_debug_part2_day6.png")
    add_image_box(
        doc,
        pdb_img2,
        "Рисунок 2 — Отладка в pdb (Breakpoints 3–4): анализ Call Stack (w), Step Into (s) в assign_task и ложных 100% в Burndown",
        width_in=5.9,
    )

    # 5. Этап 4. Описание исправленных ошибок + код ДО и ПОСЛЕ
    add_header(doc, "5. Устранение выявленных ошибок и код «До / После»", level=1)
    add_body_p(
        doc,
        "По результатам отладки устранены 4 программные ошибки (BUG-001 .. BUG-004), а также устранен "
        "инфраструктурный пробел отсутствия журналирования (BUG-005). Ниже приведены паспорта каждой "
        "исправленной ошибки и наглядное сравнение исходного кода до и после правки.",
    )

    add_header(doc, "5.1. Исправление BUG-001 и BUG-002", level=2)
    render_bug_passport_table(doc, [
        ("ID ошибки", "BUG-001"),
        ("Название", "Отсутствие нормализации логина/email и пропуск пробельного пароля"),
        ("Условия возникновения", "Регистрация логина ' pavel_dev ', повторная регистрация с тем же email в другом регистре или ввод пароля из 6 пробелов."),
        ("Ожидаемое поведение", "Пробелы по краям обрезаются, email приводится к lower-case, дубликаты и пробельные пароли отклоняются ValidationError."),
        ("Фактическое поведение", "Создавались дублирующие записи для одного человека, а вход без пробелов не находил пользователя."),
        ("Причина", "В register_user() и authenticate() использовались необработанные строки, отсутствовала проверка уникальности email и .strip() пароля."),
        ("Способ исправления", "Добавлены очистка clean_username/clean_email, метод _validate_registration() с проверкой дубля email и запрет пробельных паролей в security.py."),
        ("Результат", "Устранена"),
    ])
    render_bug_passport_table(doc, [
        ("ID ошибки", "BUG-002"),
        ("Название", "Пропуск NaN/Inf, субминутной оценки (0 мин) и падение на description=None"),
        ("Условия возникновения", "Передача estimated_hours=0.001 / float('nan') / True при создании тикета либо фильтрация задачи с description=None."),
        ("Ожидаемое поведение", "Отклонение невалидных чисел и оценок менее 1 минуты; безопасная текстовая фильтрация даже при пустом описании."),
        ("Фактическое поведение", "Задача создавалась с estimated_minutes=0 (вечный 0% прогресса), NaN падал при конвертации в int, filter_tasks падал с AttributeError."),
        ("Причина", "Отсутствовала проверка math.isfinite(), проверка isinstance(..., bool) и защита от None в строковых операциях."),
        ("Способ исправления", "Обновлен validate_task_input() (проверка bool, math.isfinite, минимум 1 мин через round), нормализация description и (t.description or '').lower()."),
        ("Результат", "Устранена"),
    ])

    diff1_img = os.path.join(BASE_DIR, "docs", "diagrams", "code_diff_bug001_day6.png")
    add_image_box(doc, diff1_img, "Рисунок 3 — Исходный код модуля авторизации ДО и ПОСЛЕ исправления BUG-001", width_in=5.8)

    diff2_img = os.path.join(BASE_DIR, "docs", "diagrams", "code_diff_bug002_day6.png")
    add_image_box(doc, diff2_img, "Рисунок 4 — Исходный код валидатора задач ДО и ПОСЛЕ исправления BUG-002", width_in=5.8)

    add_header(doc, "5.2. Исправление BUG-003 и BUG-004", level=2)
    render_bug_passport_table(doc, [
        ("ID ошибки", "BUG-003"),
        ("Название", "Ложный расчет процента закрытия скоупа в Burndown и отсутствие проверки емкости"),
        ("Условия возникновения", "Списание 100% плановых часов на незавершенную задачу (IN_PROGRESS) либо передача отрицательного capacity_hours."),
        ("Ожидаемое поведение", "completion_rate отражает долю трудоемкости задач в статусе DONE (0% при незакрытых задачах), отдельная метрика effort_rate показывает трату бюджета; capacity_hours >= 0."),
        ("Фактическое поведение", "Возвращалось completion_rate=100.0 при 0 завершенных задач, отрицательная емкость команды не блокировалась."),
        ("Причина", "В формуле completion_rate делились spent_hours на planned_hours вместо учета статуса TaskStatus.DONE."),
        ("Способ исправления", "Переработан calculate_sprint_burndown() в analytics.py (разделены completion_rate по DONE и effort_rate по часам, добавлена валидация capacity_hours и bool в log_work)."),
        ("Результат", "Устранена"),
    ])
    render_bug_passport_table(doc, [
        ("ID ошибки", "BUG-004"),
        ("Название", "Назначение задачи несуществующему пользователю и уязвимость CLI к OverflowError"),
        ("Условия возникновения", "Вызов app.assign_ticket(task_id, 'ghost_user_999') либо ввод некорректных граничных чисел в консольном меню."),
        ("Ожидаемое поведение", "Проверка наличия исполнителя в AuthService с выбросом ValidationError при его отсутствии; безопасный перехват ошибок ввода в CLI."),
        ("Фактическое поведение", "Задача привязывалась к несуществующему ID без предупреждений."),
        ("Причина", "Фасад TaskPulseApp.assign_ticket() делегировал вызов в TaskService без интеграционной валидации пользователя в AuthService."),
        ("Способ исправления", "Добавлена сверка self.auth_service.get_user(assignee_id) в assign_ticket() и расширен блок перехвата ошибок в main.py (включая OverflowError и TypeError)."),
        ("Результат", "Устранена"),
    ])

    diff34_img = os.path.join(BASE_DIR, "docs", "diagrams", "code_diff_bug003_004_day6.png")
    add_image_box(doc, diff34_img, "Рисунок 5 — Исходный код аналитики и фасада ДО и ПОСЛЕ исправления BUG-003 и BUG-004", width_in=5.8)

    # 6. Этап 5. Система логирования
    add_header(doc, "6. Организация единой системы логирования (application.log)", level=1)
    add_body_p(
        doc,
        "Для мониторинга работы программного комплекса в эксплуатации без запуска отладчика создан "
        "единый модуль журналирования src/infrastructure/logger.py (устранена проблема BUG-005). "
        "Конфигурация пути и уровня журналирования вынесена в config/settings.py (по умолчанию файл "
        "application.log, уровень DEBUG) и инициализируется автоматически при создании TaskPulseApp.",
    )
    add_body_p(
        doc,
        "Особое внимание уделено информационной безопасности журналов: реализован фильтр "
        "SensitiveDataFilter с функцией sanitize_log_text(), который на уровне обработчика (Handler) "
        "автоматически заменяет любые поля password, token, secret, jwt, salt, api_key и длинные "
        "32+ hex-токены на маркер ***REDACTED*** перед записью на диск. Сами сервисы AuthService, "
        "TaskService, TimeTrackingService и main.py логируют только идентификаторы, роли и ключи задач.",
    )

    lvl_headers = ["Уровень", "Назначение и примеры событий в TaskPulse"]
    lvl_rows = [
        ("DEBUG", "Подробная отладочная трассировка: создание сессий (ttl_min), вызов команд интерактивного CLI."),
        ("INFO", "Штатный жизненный цикл: запуск (Application started), регистрация, вход/выход, создание и перенос задач, списание Worklog, завершение (Application shutdown completed)."),
        ("WARNING", "Потенциальные проблемы и отклонения бизнес-правил: неверный пароль, отказ OBSERVER, дубликат email, превышение WIP-лимита, неизвестная команда CLI."),
        ("ERROR", "Ошибки выполнения пользовательских операций: сбой обработки CLI-действия при невалидном вводе с перехватом исключения."),
        ("CRITICAL", "Критические сбои уровня приложения: неперехваченные системные исключения при запуске в main() с записью traceback (exc_info=True)."),
    ]
    render_styled_table(doc, lvl_headers, lvl_rows, [1.2, 5.5])

    code_logger = (
        "_KV_SECRET_PATTERN = re.compile(\n"
        "    r\"(?i)\\b(password|passwd|pwd|token|secret|jwt|salt|password_hash|api_key)\\b\"\n"
        "    r\"\\s*([=:])\\s*(['\\\"]?)([^'\\\",\\s;\\]\\)]+)\\3\"\n"
        ")\n"
        "_HEX_TOKEN_PATTERN = re.compile(r\"\\b[0-9a-fA-F]{32,}\\b\")\n\n"
        "def sanitize_log_text(message: str) -> str:\n"
        "    masked = _KV_SECRET_PATTERN.sub(r\"\\1\\2\\3***REDACTED***\\3\", message)\n"
        "    return _HEX_TOKEN_PATTERN.sub(\"***REDACTED***\", masked)\n\n"
        "class SensitiveDataFilter(logging.Filter):\n"
        "    def filter(self, record: logging.LogRecord) -> bool:\n"
        "        record.msg = sanitize_log_text(record.getMessage())\n"
        "        record.args = None\n"
        "        return True"
    )
    add_code_box(doc, code_logger, "Листинг 1 — Механизм фильтрации и маскировки секретов в логах (src/infrastructure/logger.py)")

    log_img = os.path.join(BASE_DIR, "docs", "diagrams", "application_log_day6.png")
    add_image_box(
        doc,
        log_img,
        "Рисунок 6 — Реальные записи сформированного журнала application.log (уровни DEBUG, INFO, WARNING, ERROR без секретов)",
        width_in=5.8,
    )

    # 7. Этап 6. Повторное и регрессионное тестирование
    add_header(doc, "7. Результаты повторного тестирования после отладки", level=1)
    add_body_p(
        doc,
        "После внесения исправлений и интеграции логирования проведено повторное прохождение всех ранее "
        "проблемных сценариев, а также регрессионная проверка существующей функциональности с помощью "
        "дополненного набора тестов tests/test_debugging_and_logging_day6.py.",
    )
    retest_headers = ["№", "Проверяемый сценарий", "Результат до исправления", "Результат после исправления"]
    retest_rows = [
        (
            "1",
            "Запуск приложения и логирование (BUG-005)",
            "События не писались в файл; при попытке трассировки токены и пароли могли попасть в поток вывода.",
            "События запуска, операций, ошибок и завершения пишутся в application.log; пароли и токены замаскированы (***REDACTED***).",
        ),
        (
            "2",
            "Авторизация и регистрация (BUG-001)",
            "Логин ' pavel_dev ' создавал дубликат с тем же email; пароль из пробелов принимался.",
            "Логин и email нормализуются, дубликаты и пробельные пароли отклоняются ValidationError с записью WARNING.",
        ),
        (
            "3",
            "Обработка пустых и невалидных данных (BUG-002)",
            "Оценка 0.001 ч превращалась в 0 мин; float('nan') и description=None приводили к сбою Runtime Error.",
            "Некорректные числа, NaN/Inf, bool и оценка < 1 мин блокируются на границе; filter_tasks работает безопасно.",
        ),
        (
            "4",
            "Основные функции: назначение и Burndown (BUG-003, BUG-004)",
            "assign_ticket('ghost_user_999') проходил; Burndown выдавал completion_rate=100% при 0 задач в DONE.",
            "Несуществующий исполнитель отклоняется; completion_rate честно показывает 0% до DONE и 100% после закрытия.",
        ),
        (
            "5",
            "Обработка ошибок и регрессия (33 теста pytest)",
            "На момент Дня 5 — 26 тестов без проверок новых граничных кейсов и без логгера.",
            "33/33 тестов pytest пройдены успешно (100% pass), покрытие кода — 90% (фасад app.py — 100%), новых сбоев нет.",
        ),
    ]
    render_styled_table(doc, retest_headers, retest_rows, [0.35, 1.65, 2.35, 2.35], highlight_last_col=True)

    pytest_img = os.path.join(BASE_DIR, "docs", "diagrams", "pytest_day6_screenshot.png")
    add_image_box(
        doc,
        pytest_img,
        "Рисунок 7 — Результаты повторного и регрессионного тестирования в pytest (33 passed, 90% coverage)",
        width_in=5.6,
    )

    # 8. Этап 7. GitHub и скриншот коммита
    add_header(doc, "8. Ссылка на GitHub-репозиторий и скриншот выполненного коммита", level=1)
    add_body_p(
        doc,
        "Перед сохранением изменений проверен вывод git status и команда git check-ignore -v application.log: "
        "файл журнала application.log надежно исключается маской *.log в файле .gitignore и не попадает в Git. "
        "Все исправления кода, система логирования и тесты сохранены в репозитории коммитом формата Conventional Commits.",
    )
    add_callout(
        doc,
        "URL репозитория: https://github.com/pahauniti/taskpulse-tracker\n"
        "Ветка: main\n"
        "Коммит исправлений и логирования: fca184c fix: resolve application bugs and add logging\n"
        "Проверка исключения логов: .gitignore:3:*.log -> application.log (игнорируется)",
        title="Фиксация Дня 6 в системе контроля версий Git",
    )
    git_img = os.path.join(BASE_DIR, "docs", "diagrams", "git_commit_day6_screenshot.png")
    add_image_box(
        doc,
        git_img,
        "Рисунок 8 — Скриншот выполненного коммита Дня 6 (git log -n 2 --stat)",
        width_in=5.7,
    )

    # 9. Контрольные вопросы Дня 6 (12 вопросов строго по ТЗ)
    add_header(doc, "9. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Что такое отладка программного обеспечения?",
            "Отладка (debugging) — это процесс поиска, локализации, анализа первопричины и устранения "
            "ошибок (багов) в исходном коде программы с использованием специализированных инструментов "
            "отладчика, трассировки выполнения и журналов событий.",
        ),
        (
            "2. Чем синтаксическая ошибка отличается от логической?",
            "Синтаксическая ошибка нарушает правила грамматики языка программирования, из-за чего интерпретатор "
            "или компилятор вообще отказывается запускать программу (SyntaxError). Логическая ошибка позволяет "
            "программе запуститься и отработать без падений, но приводит к неверному результату (например, "
            "неправильная формула расчёта процента завершения спринта).",
        ),
        (
            "3. Что такое Runtime Error?",
            "Runtime Error (ошибка времени выполнения) — это исключительная ситуация, возникающая не на этапе "
            "разбора синтаксиса, а непосредственно в момент исполнения программы при определённых данных или "
            "условиях (например, AttributeError при вызове .lower() у значения None или ValueError при "
            "конвертации float('nan') в целое число).",
        ),
        (
            "4. Для чего используются точки останова?",
            "Точки останова (Breakpoints) предназначены для контролируемой приостановки выполнения программы "
            "в заранее указанных строках исходного кода, чтобы разработчик мог в живом состоянии осмотреть "
            "значения локальных и глобальных переменных и проверить логику ветвления до момента сбоя.",
        ),
        (
            "5. Чем Step Into отличается от Step Over?",
            "Команда Step Over (в pdb — next / n) выполняет текущую строку целиком: если в ней есть вызов "
            "другой функции, отладчик выполнит её «под капотом» и остановится на следующей строке текущего "
            "метода. Команда Step Into (в pdb — step / s) заходит внутрь вызываемой функции и останавливается "
            "на её первой строке для детального анализа её работы.",
        ),
        (
            "6. Что такое Call Stack?",
            "Call Stack (стек вызовов) — это динамическая структура данных, отражающая цепочку активных "
            "вложенных вызовов функций и методов от точки входа программы до текущей строки, на которой "
            "остановился отладчик или возникло исключение. Просмотр стека (команда where / w) позволяет понять, "
            "каким маршрутом управление пришло в проблемный участок кода.",
        ),
        (
            "7. Для чего используются Chrome DevTools?",
            "Chrome DevTools — это встроенный набор инструментов разработчика в браузерах на базе Chromium, "
            "предназначенный для отладки клиентского JavaScript/TypeScript кода (Breakpoints, Call Stack, Watch), "
            "инспектирования DOM-дерева и CSS-стилей, анализа сетевых HTTP/REST запросов (Network), профилирования "
            "производительности и утечек памяти, а также проверки куки и локального хранилища.",
        ),
        (
            "8. Что такое логирование и зачем оно необходимо?",
            "Логирование — это упорядоченная автоматическая запись хронологических событий о работе программы "
            "в файл (например, application.log) или централизованное хранилище. Оно необходимо для отслеживания "
            "последовательности действий пользователей, расследования сбоев на сервере или у пользователя, "
            "где невозможно подключить интерактивный отладчик, и аудита безопасности.",
        ),
        (
            "9. Чем уровни INFO, WARNING и ERROR отличаются друг от друга?",
            "INFO фиксирует штатные, ожидаемые события жизненного цикла (запуск, успешный вход, создание "
            "задачи). WARNING предупреждает о некритических отклонениях или подозрительном вводе, при которых "
            "система продолжает работу (неверный пароль, превышение WIP-лимита). ERROR регистрирует факт сбоя "
            "конкретной операции или перехваченного исключения, помешавшего выполнить запрос пользователя.",
        ),
        (
            "10. Почему нельзя сохранять пароли пользователей в логах?",
            "Файлы журналов обычно хранятся в открытом текстовом виде, пересылаются в системы мониторинга и "
            "доступны широкому кругу инженеров поддержки. Запись паролей, токенов сессий или секретных ключей "
            "в лог грубо нарушает требования безопасности и приводит к компрометации аккаунтов при малейшем "
            "доступе посторонних к log-файлам. Для защиты в TaskPulse применяется фильтр SensitiveDataFilter.",
        ),
        (
            "11. Что такое регрессионное тестирование?",
            "Регрессионное тестирование — это повторный прогон существующих тестов после внесения исправлений "
            "или добавления новых возможностей, направленный на проверку того, что правки не сломали уже "
            "работающую ранее функциональность в других модулях программы.",
        ),
        (
            "12. Почему после исправления ошибки необходимо повторно проверять приложение?",
            "Исправление одного дефекта может либо не полностью закрывать граничные случаи исходного сценария, "
            "либо непреднамеренно затронуть смежные компоненты (как показала отладка BUG-003 и BUG-004, "
            "изменившие требования к передаваемому user_id и расчету метрик в интеграционных тестах). "
            "Повторная проверка документально подтверждает устранение бага и отсутствие регрессий.",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 10. Вывод по выполненной работе
    add_header(doc, "10. Вывод по выполненной работе", level=1)
    add_body_p(
        doc,
        "В ходе шестого дня производственной практики освоены приемы классификации ошибок, практической "
        "отладки с использованием Python Debugger (pdb) и организации безопасной системы журналирования. "
        "На основе первичного аудита кодовой базы «TaskPulse» выявлены 5 проблем и устранены 4 конкретные "
        "ошибки обработки данных, логики Burndown-аналитики и межмодульной интеграции (BUG-001 .. BUG-004).",
    )
    add_body_p(
        doc,
        "Внедрен единый модуль логирования (src/infrastructure/logger.py) с сохранением событий уровней "
        "DEBUG–CRITICAL в файл application.log и автоматической фильтрацией секретов (SensitiveDataFilter). "
        "Повторное и регрессионное тестирование подтвердило стабильность работы: все 33 автотеста pytest "
        "пройдены успешно (покрытие кода 90%, фасад app.py — 100%), а временные файлы и журналы надежно "
        "исключены из Git через .gitignore.",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-6-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет Дня 6 сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День6_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day6_report()
