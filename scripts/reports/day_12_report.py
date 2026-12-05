"""
Генератор официального отчета по практике: День 12.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Оценка качества программного обеспечения с использованием метрик».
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
                if any(k in val for k in ("Отлично", "Высокий", "-", "+")):
                    if "Отлично" in val or val.startswith("-") or val.startswith("+"):
                        r.font.color.rgb = RGBColor(16, 125, 85)
                    elif "Высокий" in val:
                        r.font.color.rgb = RGBColor(185, 28, 28)
                elif "Хорошо" in val:
                    r.font.color.rgb = RGBColor(3, 105, 161)
                elif "Удовл." in val or "Требует" in val or "Средний" in val:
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
        "День 12. Оценка качества программного обеспечения\n"
        "с использованием метрик\n\n"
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

    add_header(doc, "2.1. Метрики исходного кода", level=2)
    add_body_p(
        doc,
        "Метрики исходного кода позволяют количественно оценить объём, структурированность и "
        "сопровождаемость программы без опоры на субъективные впечатления. К базовым показателям "
        "относятся: LOC (Lines of Code — число исполняемых строк кода без пустых и комментариев), "
        "CLOC (число строк комментариев и docstrings), количество файлов и функций, средняя длина "
        "функции (L_avg), цикломатическая сложность по Маккейбу V(G), процент дублирования кода "
        "(Code Duplication), а также связанность между модулями (Coupling) и внутренняя связность "
        "компонента (Cohesion).",
    )

    add_header(doc, "2.2. Метрики тестирования", level=2)
    add_body_p(
        doc,
        "Метрики тестирования характеризуют полноту верификации и плотность дефектов продукта: "
        "Test Pass Rate (доля успешно пройденных проверок), Test Coverage (покрытие инструкций и "
        "условных ветвлений исходного кода), Defect Density (плотность дефектов на 1000 строк кода), "
        "Defect Removal Efficiency (DRE — доля устранённых дефектов от всех обнаруженных) и динамика "
        "количества найденных и закрытых ошибок.",
    )

    add_header(doc, "2.3. Метрики производительности", level=2)
    add_body_p(
        doc,
        "Метрики производительности измеряют скорость реакции программы и расходование аппаратных "
        "ресурсов: время холодного запуска приложения, время выполнения типовых бизнес-операций и "
        "ответа на запрос, потребление оперативной памяти (RAM), нагрузку на процессор и время "
        "обработки массивов данных. Измерения выполняются сериями повторений (не менее 5 прогонов) "
        "в идентичных условиях с анализом среднего значения и разброса.",
    )

    add_header(doc, "2.4. Метрики удобства использования (UX)", level=2)
    add_body_p(
        doc,
        "Метрики юзабилити оценивают практическую эргономику интерфейса для пользователя: "
        "количество действий (кликов, шагов ввода), необходимых для достижения цели, затраченное "
        "время выполнения сценария, число пользовательских ошибок или ложных переходов, "
        "понятность подсказок и доступность ключевых функций без изучения исходного кода.",
    )


def build_day12_report():
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.79)
        section.bottom_margin = Inches(0.79)
        section.left_margin = Inches(1.18)
        section.right_margin = Inches(0.59)

    print("[*] Формирование титульного листа Дня 12...")
    build_title_page(doc)

    # 1. Цель и задачи работы
    add_header(doc, "1. Цель и задачи работы", level=1)
    add_body_p(
        doc,
        "Изучение метрик качества программного обеспечения, проведение количественной и качественной "
        "оценки исходного кода, тестового покрытия, производительности, потребления памяти и UX "
        "собственного программного проекта «TaskPulse», а также обоснование и практическая реализация "
        "рекомендаций по улучшению с повторным замером результатов.",
        bold_prefix="Тема дня (05.12.2026): ",
    )

    # 2. Теоретическая часть
    add_theory_section(doc)

    # 3. Описание исследуемого проекта
    add_header(doc, "3. Описание исследуемого проекта и методика измерений", level=1)
    add_body_p(
        doc,
        "Исследуемый программный комплекс «TaskPulse v1.0.0» представляет собой лёгкий трекер задач и "
        "Канбан-доску на языке Python с модульной архитектурой (domain, modules/auth, modules/tasks, "
        "modules/time_tracking, infrastructure, config, фасад TaskPulseApp и точка входа main.py).",
    )
    env_rows = [
        ("Базовая ревизия и ветка", "main (коммит 1825fdb) -> ветка анализа analysis/quality-metrics"),
        ("Операционная система и Python", "Windows 11 Pro (сборка 10.0.26100), Python 3.12.10"),
        ("Инструменты замеров", "ast / tokenize, ruff 0.17.6 (C901), pytest 9.2.0 + coverage 7.17.2, time.perf_counter, tracemalloc"),
        ("Документация метрик", "docs/metrics/ (METRICS_PLAN.md, CODE_METRICS.md, PERFORMANCE_REPORT.md, UX_REPORT.md, QUALITY_ASSESSMENT.md)"),
    ]
    render_styled_table(doc, ["Параметр среды анализа", "Значение"], env_rows, [2.2, 4.4])

    # 4. Выбранные метрики
    add_header(doc, "4. Выбранные метрики проекта (Задание 1)", level=1)
    add_body_p(
        doc,
        "Для комплексной оценки TaskPulse сформирована система из 12 измеримых метрик (при норме "
        "минимум 10): 4 метрики кода, 3 тестирования, 3 производительности/памяти и 2 UX "
        "(детальное обоснование зафиксировано в docs/metrics/METRICS_PLAN.md):",
    )
    m_rows = [
        ("M-01", "LOC и количество файлов", "Размер чистого продуктового кода", "AST + tokenize (collect_day12_metrics.py)"),
        ("M-02", "CLOC и % документирования", "Комментарии # и docstrings к LOC", "AST-парсинг строковых узлов и #"),
        ("M-03", "Средняя длина функции L_avg", "Компактность и декомпозиция функций", "L_avg = L_total / N_functions"),
        ("M-04", "Сложность Маккейба V(G) и дубликаты", "Число путей ветвления и копипаст", "Формула E-N+2P, ruff C901, окна 5 строк"),
        ("M-05", "Test Pass Rate", "Доля успешных автотестов", "Отчёт pytest: (passed/executed)*100%"),
        ("M-06", "Test Coverage (Stmts & Branches)", "Покрытие инструкций и ветвлений", "pytest --cov=src --cov-branch"),
        ("M-07", "DRE и Плотность дефектов (DD)", "Устранение багов и баги на 1000 LOC", "Журнал BUG-001..009 и формулы"),
        ("M-08", "Время холодного запуска (--demo)", "Скорость старта CLI и E2E-демо", "5 прогонов subprocess (perf_counter)"),
        ("M-09", "Время операций ядра", "Скорость Auth, 100 тикетов, 200 ворклогов", "5 прогонов в изолированном цикле"),
        ("M-10", "Пиковая память RAM (доп.)", "Пиковое выделение объектов ядра", "Модуль профилирования tracemalloc"),
        ("M-11", "Количество действий (UX)", "Число шагов пользователя в сценарии", "Подсчёт вводов в --interactive"),
        ("M-12", "Время сценария и UX-ошибки", "Скорость и тупики интерфейса CLI", "Сценарии UX-01..UX-03 и анализ ошибок"),
    ]
    render_styled_table(
        doc,
        ["ID", "Метрика", "Что измеряет", "Способ получения"],
        m_rows,
        [0.6, 1.8, 2.1, 2.1],
    )
    add_body_p(
        doc,
        "Важность метрик для TaskPulse: M-01..M-04 контролируют соблюдение модульности (< 800 строк) и "
        "предотвращают копипаст RBAC-проверок; M-05..M-07 подтверждают отсутствие регрессий ядра и "
        "закрытие всех дефектов; M-08..M-10 отделяют намеренную криптографическую задержку PBKDF2 "
        "(защита паролей) от быстрых операций Kanban и исключают утечки иммутабельных структур; "
        "M-11 и M-12 выявляют лишние шаги и неочевидные переходы в интерактивном CLI.",
    )

    # 5. Анализ исходного кода
    add_header(doc, "5. Анализ исходного кода (Задание 2)", level=1)
    add_body_p(
        doc,
        "Проведён точный раздельный подсчёт по 20 продуктовым файлам (src/ и config/) и 10 тестовым "
        "модулям (tests/). В рабочем коде зафиксировано 2 084 физических строки, 292 пустых, "
        "193 строки комментариев и docstrings (CLOC = 12.07% к LOC) и 1 599 чистых строк кода (LOC). "
        "В тестовом наборе дополнительно 1 034 чистые строки кода (1 449 физических).",
    )
    add_body_p(
        doc,
        "Всего в рабочем коде выделено 84 функции и метода с суммарной протяжённостью L_total = 1 319 строк. "
        "Средняя длина функции составила: L_avg = 1 319 / 84 = 15.70 строк. Лишь одна функция превысила "
        "ориентир в 50 строк — TaskService.create_task (61 строка из-за многострочного конструктора "
        "сущности Task).",
    )
    add_callout(
        doc,
        "1) transition_task_status (contracts.py:156): N = 8 узлов (включая единый Exit), E = 10 рёбер, P = 1 -> V(G) = 10 - 8 + 2*1 = 4 (совпадает с ruff C901: 4).\n"
        "2) validate_password_strength (validators.py:127): N = 8 узлов, E = 10 рёбер, P = 1 -> V(G) = 10 - 8 + 2*1 = 4 (совпадает с ruff C901: 4).\n"
        "3) TaskService.filter_tasks (tasks/service.py:239): граф по 4 условиям if -> N = 9, E = 12, P = 1 -> V(G) = 5 (ruff C901); при раскрытии 4 списочных генераторов в AST: V_AST(G) = 9 (самая сложная функция до улучшения).",
        title="Пошаговый расчёт цикломатической сложности Маккейба V(G) = E - N + 2P",
    )
    add_body_p(
        doc,
        "Оконный анализ дублирования (>= 5 строк) выявил 2.04% совпадений (4 фрагмента / 32 строки), "
        "которые при проверке оказались повторяющимися сигнатурами аргументов между фасадом app.py и "
        "сервисами, а не копипастом бизнес-логики (функционального дублирования 0%). Наибольшая "
        "связанность (7 внутренних импортов) закономерно сосредоточена в фасаде src/app.py.",
    )
    shots_dir = os.path.join(BASE_DIR, "docs", "testing", "screenshots")
    add_image_box(
        doc,
        os.path.join(shots_dir, "01_code_metrics_ruff_day12.png"),
        "Рисунок 1 — Измерения LOC/CLOC/L_avg и проверка цикломатической сложности Ruff C901",
        width_in=6.2,
    )

    # 6. Оценка тестирования
    add_header(doc, "6. Оценка качества тестирования (Задание 3)", level=1)
    add_body_p(
        doc,
        "По результатам автоматического тестирования (pytest --cov=src --cov-branch) на базовой сборке "
        "выполнено 75 автотестов, все 75 пройдены успешно (0 ошибок), общее покрытие 95.1% "
        "(Statements: 861/903 = 95.35%, Branches: 144/154 = 93.51%). После добавления 2 тестов в "
        "рамках Задания 7 количество тестов выросло до 77 passed, а покрытие — до 96.0%.",
    )
    add_callout(
        doc,
        "1. Процент успешных тестов: PassRate = (75 / 75) * 100% = 100.0% (после R-01..R-03: 77 / 77 = 100.0%).\n"
        "2. Эффективность устранения дефектов (BUG-001..BUG-004 Дня 6 + BUG-005..BUG-009 Дня 9/11):\n"
        "   DRE = (N_fixed / N_found) * 100% = (9 / 9) * 100% = 100.0% (на момент завершения Дня 9: 4/5 = 80.0%, т.к. BUG-009 закрыт в День 11).\n"
        "3. Плотность дефектов по базовому размеру продуктового кода (LOC = 1 599):\n"
        "   DD = (N_defects / LOC) * 1000 = (9 / 1599) * 1000 = 5.63 дефекта на 1 000 строк кода.",
        title="Расчёт метрик качества тестирования и надёжности",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "02_pytest_coverage_metrics_day12.png"),
        "Рисунок 2 — Прогон Ruff (0 errors) и таблица покрытия pytest-cov (77 passed, 96.0% coverage)",
        width_in=6.2,
    )

    # 7. Измерение производительности
    add_header(doc, "7. Измерение производительности и памяти (Задание 4)", level=1)
    add_body_p(
        doc,
        "Измерены 4 операции в одинаковых условиях по 5 запусков каждая (таймер time.perf_counter) "
        "плюс пиковое выделение памяти через tracemalloc при нагрузке 100 задач и 200 записей времени.",
    )
    perf_rows = [
        ("Холодный запуск --demo", "494.26", "487.53", "485.35", "482.76", "486.21", "487.221 мс", "11.50 мс (2.4%)"),
        ("Auth (reg+login PBKDF2)", "197.08", "199.02", "199.37", "198.42", "197.30", "198.238 мс", "2.29 мс (1.2%)"),
        ("100 задач + доска", "8.80", "8.97", "8.88", "8.72", "8.70", "8.811 мс", "0.28 мс (3.1%)"),
        ("200 ворклогов + Burndown", "21.22", "21.52", "21.25", "20.66", "20.81", "21.090 мс", "0.86 мс (4.1%)"),
    ]
    render_styled_table(
        doc,
        ["Операция", "З-1", "З-2", "З-3", "З-4", "З-5", "T_avg", "Разброс"],
        perf_rows,
        [1.7, 0.55, 0.55, 0.55, 0.55, 0.55, 0.95, 1.2],
    )
    add_body_p(
        doc,
        "Относительный разброс во всех сериях составил от 1.2% до 4.1% — замеры воспроизводимы. "
        "Около 198 мс при регистрации и входе намеренно тратятся на два прогона криптостойкого "
        "PBKDF2-HMAC-SHA256 (100 000 итераций), тогда как логика доски и аналитики исполняется за "
        "8.8–21.1 мс. Пиковая память tracemalloc составила 119.01 KB (0.116 MB).",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "03_perf_benchmark_table_day12.png"),
        "Рисунок 3 — Сводный график производительности и профилирования оперативной памяти",
        width_in=6.2,
    )

    # 8. Оценка удобства использования (UX)
    add_header(doc, "8. Оценка удобства использования UX (Задание 5)", level=1)
    add_body_p(
        doc,
        "Проверены 3 типовых пользовательских сценария в интерактивном консольном меню (--interactive). "
        "Начальное состояние: запущенный терминальный клиент с авторизованной сессией admin.",
    )
    ux_rows = [
        ("UX-01. Создание задачи с оценкой", "4", "427.33 мс (авто) / ~18 с", "Нет подсказки диапазона (0.02..1000) и дефолта 2.0"),
        ("UX-02. Перевод статуса (BACKLOG -> TODO)", "4", "403.20 мс (авто) / ~16 с", "Вынужденный шаг 1.Доска; статичный список 5 статусов спровоцировал INVALID_STATUS_TRANSITION"),
        ("UX-03. Списание времени + Burndown", "5", "391.43 мс (авто) / ~22 с", "Вынужденный шаг 1.Доска; сырые английские ключи отчёта в пункте 5"),
    ]
    render_styled_table(
        doc,
        ["Пользовательский сценарий", "Действия", "Время", "Зафиксированные проблемы"],
        ux_rows,
        [1.8, 0.7, 1.3, 2.8],
    )
    add_body_p(
        doc,
        "Примечательно, что при первичном тестировании UX-02 выбор пункта 3 (IN_PROGRESS) для новой "
        "задачи в BACKLOG привёл к ошибке INVALID_STATUS_TRANSITION, так как CLI не показывал текущий "
        "статус задачи и разрешённые переходы перед вводом номера.",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "04_ux_cli_before_vs_after_day12.png"),
        "Рисунок 4 — Сравнение прохождения сценария UX-02 в CLI до и после внедрения подсказок (R-01)",
        width_in=6.2,
    )

    # 9. Сводная таблица метрик
    add_header(doc, "9. Сводная таблица всех метрик проекта (Задание 6)", level=1)
    sum_rows = [
        ("LOC / Число файлов (src+config)", "1 599 / 20 файлов", "< 800 стр./файл", "Отлично", "Модульность выдержана (max = 362)"),
        ("CLOC / Индекс документирования", "193 (12.07%)", ">= 10%", "Хорошо", "Есть Google Docstrings всех модулей"),
        ("Средняя длина функции L_avg", "15.70 строк (84 ф-ции)", "10–25 (макс <= 50)", "Хорошо", "Лишь create_task = 61 строка"),
        ("Сложность Маккейба V(G) / Дубликаты", "V_avg=2.31, max 9 / 2.04%", "V <= 10, логика 0%", "Хорошо", "filter_tasks перегружена 4 проходами"),
        ("Test Pass Rate (pytest)", "100.0% (75 / 75)", "100%", "Отлично", "Проходит локально и в CI GitHub Actions"),
        ("Test Coverage (pytest-cov)", "95.1% (Stmts 95.4% / Br 93.5%)", ">= 80%", "Отлично", "Ниже среднего только logger (83.3%) и main (84.5%)"),
        ("DRE / Плотность дефектов (DD)", "100% (9/9) / 5.63 на KLOC", "DRE >= 90%", "Отлично", "Все 9 багов закрыты и покрыты регрессией"),
        ("Среднее время запуска (--demo)", "487.221 мс", "<= 1000 мс", "Отлично", "Разброс 2.4%, старт < 0.5 с"),
        ("Скорость ядра (Auth / 100t / 200wl)", "198.24 / 8.81 / 21.09 мс", "< 500 / < 50 мс", "Отлично", "Доска и Burndown сверхбыстрые, PBKDF2 ~198 мс"),
        ("Пиковая память (tracemalloc)", "119.01 KB (0.116 MB)", "< 10 MB", "Отлично", "Иммутабельные структуры без утечек"),
        ("Среднее число действий UX", "4.33 действия (4/4/5)", "<= 3–4 действия", "Удовл.", "Лишний просмотр 1.Доска перед 3 и 4"),
        ("UX-ошибки и подсказки CLI", "4 шероховатости", "0 тупиков", "Требует доработки", "Риск INVALID_STATUS_TRANSITION в 3.Статус"),
    ]
    render_styled_table(
        doc,
        ["Метрика", "Полученное значение", "Допустимый порог", "Оценка", "Комментарий"],
        sum_rows,
        [1.55, 1.35, 1.0, 0.85, 1.85],
        highlight_col=3,
    )

    # 10. Рекомендации и сравнение До / После
    add_header(doc, "10. Рекомендации и повторная оценка «До / После» (Задание 7)", level=1)
    rec_rows = [
        ("R-01. Слепой ввод и стат. меню статусов в CLI", "UX-02/03: 4–5 шагов и сбой BACKLOG->IN_PROGRESS", "Добавить вывод доступных задач (TP-XXX [STATUS]), разрешённых переходов и подсказки диапазона часов"),
        ("R-02. 4 каскадных прохода в TaskService.filter_tasks", "V_AST(G) = 9 (пик по проекту)", "Вынести _matches_filter() и свести фильтрацию к одному линейному проходу"),
        ("R-03. Пробелы покрытия в main.py (84.5%) и logger.py", "Отчёт pytest-cov", "Добавить тесты на интерактивные подсказки CLI и финальный статус"),
        ("R-04. Превышение 50 строк в TaskService.create_task", "Длина метода = 61 строка", "Выделить валидацию аргументов тикета в вспомогательный метод"),
        ("R-05. Английские ключи словаря в 5.Burndown", "UX-03: вывод planned_hours/effort_rate", "Привести форматирование отчёта в CLI к табличному русскоязычному виду"),
    ]
    render_styled_table(
        doc,
        ["Рекомендация", "Фактическое подтверждение", "Предлагаемое улучшение"],
        rec_rows,
        [1.8, 1.9, 2.9],
    )
    add_body_p(
        doc,
        "Для немедленной реализации без ломки архитектуры выбраны R-01 (в src/main.py добавлены "
        "_print_available_tasks и _print_transition_hint), R-02 (в src/modules/tasks/service.py "
        "добавлен предикат _matches_filter) и частично R-03 (2 новых теста в tests/). Повторные замеры "
        "подтвердили измеримый эффект: сложность filter_tasks упала с 9 до 2, пиковое V_AST(G) "
        "по проекту снизилось с 9 до 6 (-33.3%), действия в UX-02 сократились с 4 до 3 (-25%), "
        "в UX-03 — с 5 до 4 (-20%), а общее покрытие кода выросло с 95.1% до 96.0% (77/77 passed).",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "05_quality_improvements_summary_day12.png"),
        "Рисунок 5 — Сравнительная сводка ключевых метрик качества «До» и «После» улучшений R-01..R-03",
        width_in=6.2,
    )

    # 11. Контрольные вопросы
    add_header(doc, "11. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Что такое метрика качества программного обеспечения?",
            "Метрика качества ПО — это формализованная количественная мера свойства программного "
            "продукта или процесса разработки (сложности кода, покрытия тестами, скорости отклика, "
            "плотности дефектов, числа пользовательских действий), позволяющая объективно оценивать и "
            "сравнивать качество на основе измерений.",
        ),
        (
            "2. Чем LOC отличается от CLOC?",
            "LOC (Lines of Code) учитывает строки исполняемого и декларативного кода программы без "
            "пустых строк и комментариев (в TaskPulse — 1 599 строк), а CLOC (Comment Lines of Code) "
            "подсчитывает только строки комментариев # и документационных строк docstrings (193 строки).",
        ),
        (
            "3. Что показывает цикломатическая сложность?",
            "Цикломатическая сложность Маккейба V(G) = E - N + 2P показывает количество линейно "
            "независимых маршрутов выполнения через граф потока управления функции, то есть минимально "
            "необходимое число тестовых сценариев для полного покрытия ветвлений.",
        ),
        (
            "4. Почему высокая цикломатическая сложность может быть проблемой?",
            "Функции с высоким V(G) (> 10–15) сложнее читать, труднее модифицировать без побочных "
            "эффектов и заметно затратнее покрывать модульными тестами, так как число комбинаций условий "
            "быстро растёт.",
        ),
        (
            "5. Что такое Test Pass Rate?",
            "Test Pass Rate — это процент успешно выполненных тестов от общего числа запущенных за "
            "прогон: PassRate = (N_passed / N_executed) * 100%. В TaskPulse показатель равен 100.0% (77/77).",
        ),
        (
            "6. Чем покрытие требований отличается от покрытия исходного кода?",
            "Покрытие требований проверяет, все ли заявленные функции из ТЗ (FR-01..FR-12) проверены "
            "тест-кейсами независимо от кода. Покрытие кода (Code Coverage) показывает долю реально "
            "исполненных строк и ветвлений кода (в TaskPulse 96.0%), но не гарантирует, что не забыто "
            "какое-либо бизнес-требование.",
        ),
        (
            "7. Для чего рассчитывается плотность дефектов?",
            "Плотность дефектов DD = (N_defects / LOC) * 1000 нормирует число обнаруженных багов на "
            "1000 строк кода, позволяя корректно сравнивать качество модулей разного размера или версий "
            "продукта в динамике.",
        ),
        (
            "8. Как правильно измерять производительность приложения?",
            "Замеры нужно проводить серией повторений (от 5 раз) в одинаковых изолированных условиях "
            "высокоточным таймером (time.perf_counter), анализируя не только среднее T_avg, но и минимум, "
            "максимум и разброс, чтобы отделить реальные узкие места от фоновых выбросов ОС.",
        ),
        (
            "9. Какие показатели позволяют оценить удобство использования?",
            "Количество действий пользователя для достижения цели, время выполнения сценария, число "
            "ошибок или тупиковых попыток оператора, полнота контекстных подсказок и наличие лишних "
            "переходов (как обязательный заход в 1.Доска до внедрения R-01).",
        ),
        (
            "10. Почему нельзя оценивать качество программы только по одной метрике?",
            "Любая одиночная метрика искажает картину: высокий LOC не означает хороший код, 100% "
            "Test Pass Rate может скрывать низкое покрытие или плохую эргономику (как было с UX-02 до R-01), "
            "а быстрая авторизация за 1 мс означала бы отказ от криптостойкого PBKDF2. Качество "
            "оценивается только сбалансированной системой метрик.",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 12. Итоговые выводы
    add_header(doc, "12. Итоговые выводы", level=1)
    add_body_p(
        doc,
        "В ходе двенадцатого дня производственной практики проведена комплексная количественная и "
        "качественная оценка программного продукта «TaskPulse v1.0.0» по 12 метрикам четырёх "
        "категорий. Подтверждены чистая модульная структура (1 599 -> 1 634 LOC, 0% функционального "
        "дублирования), высокая надёжность тестирования (PassRate 100%, DRE 100%, плотность дефектов "
        "5.63 на KLOC) и стабильная производительность операций (8.4–22.1 мс при пике RAM ~125 KB).",
    )
    add_body_p(
        doc,
        "На основании замеров сформированы рекомендации R-01..R-05 и сразу реализованы R-01, R-02 и "
        "R-03: добавлены контекстные подсказки задач и допустимых переходов в CLI, упрощена функция "
        "TaskService.filter_tasks (снижение пикового V_AST(G) с 9 до 6) и расширены автотесты. "
        "Повторные измерения зафиксировали сокращение среднего числа пользовательских действий на 15.2% "
        "(до 3.67) и рост общего покрытия ветвлений до 96.0% (77/77 passed, Ruff 0 errors).",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-12-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет Дня 12 сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День12_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day12_report()
