"""
Генератор официального отчета по практике: День 10.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Автоматизированное тестирование и настройка CI».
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


def set_cell_margins(cell, top=80, bottom=80, left=105, right=105):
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
        r_prefix.font.name = 'Times New Roman'
        r_prefix.font.size = Pt(12)
        r_prefix.bold = True

    r_text = p.add_run(text)
    r_text.font.name = 'Times New Roman'
    r_text.font.size = Pt(12)
    return p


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
    r_cap.font.name = 'Times New Roman'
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
        r.font.name = 'Times New Roman'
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
            r.font.name = 'Times New Roman'
            r.font.size = Pt(9.0)
            if col_idx == 0:
                r.bold = True
            if highlight_col is not None and col_idx == highlight_col:
                r.bold = True
                if any(ok in val for ok in ("Passed", "100.0%", "Success", "+")):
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
        "День 10. Автоматизированное тестирование и настройка CI\n\n"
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


def build_day10_report():
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.79)
        section.bottom_margin = Inches(0.79)
        section.left_margin = Inches(1.18)
        section.right_margin = Inches(0.59)

    print("[*] Формирование титульного листа Дня 10...")
    build_title_page(doc)

    # 1. Цель и задачи работы
    add_header(doc, "1. Цель и задачи работы", level=1)
    add_body_p(
        doc,
        "Изучение автоматизированного тестирования, настройка тестового инструмента, разработка "
        "модульных тестов, замер покрытия кода и настройка непрерывной интеграции (CI) на GitHub Actions.",
        bold_prefix="Тема дня: ",
    )
    add_body_p(
        doc,
        "Настроить стандартизированную среду автоматического тестирования для программного проекта «TaskPulse», "
        "выбрать критичные функции и разработать изолированные модульные тесты с проверкой граничных и исключительных "
        "случаев, проанализировать Statement/Branch/Function/Line покрытие, настроить workflow GitHub Actions и проверить "
        "способность CI пропускать корректные сборки и блокировать регрессионные поломки.",
        bold_prefix="Цель работы: ",
    )

    # 2. Теоретическая часть
    add_header(doc, "2. Теоретическая часть (2.1 – 2.5)", level=1)
    add_body_p(
        doc,
        "Автоматизированное тестирование использует программные скрипты для воспроизводимой проверки корректности ПО "
        "без участия человека. В отличие от ручного прогона (День 9), автотесты выполняются за секунды при каждом изменении, "
        "исключают человеческую усталость и подходят для регрессионных и граничных проверок, однако не заменяют ручное "
        "UX/исследовательское тестирование.",
        bold_prefix="2.1. Автоматизированное тестирование: ",
    )
    add_body_p(
        doc,
        "Unit Testing проверяет отдельный изолированный компонент (функцию или метод) на заранее заданных данных "
        "и контролирует соответствие результата или выброс ожидаемого исключения без зависимости от внешних систем.",
        bold_prefix="2.2. Модульное тестирование: ",
    )
    add_body_p(
        doc,
        "Vitest — современный быстрый test-runner для экосистемы JS/TS, использующий describe() (группировка набора тестов), "
        "test()/it() (отдельный сценарий) и expect() с матчерами (toBe, toEqual, toThrow) плюс провайдер @vitest/coverage-v8. "
        "Так как проект TaskPulse написан на Python 3.12 (переписывать на JS по условию не требуется), в качестве прямого "
        "индустриального аналога Vitest выбран pytest 9.2.0 + pytest-cov 7.1.0.",
        bold_prefix="2.3. Vitest и обоснование выбора pytest для Python: ",
    )
    add_body_p(
        doc,
        "Statement Coverage отражает долю выполненных инструкций, Branch Coverage — долю пройденных ветвей условий if/else, "
        "Function Coverage — долю вызванных функций и методов, Line Coverage — долю выполненных исполняемых строк. "
        "В отличие от покрытия требований (75.0% FR из Дня 8), эти метрики измеряют выполнение написанного исходного кода.",
        bold_prefix="2.4. Покрытие кода тестами: ",
    )
    add_body_p(
        doc,
        "Continuous Integration (CI) автоматически собирает проект и прогоняет тесты при каждом push или Pull Request. "
        "GitHub Actions запускает сценарии, описанные в .github/workflows/tests.yml, на облачном раннере (ubuntu-latest).",
        bold_prefix="2.5. Непрерывная интеграция (CI): ",
    )

    # 3. Анализ проекта и выбор функций (Задание 1)
    add_header(doc, "3. Анализ проекта и выбор функций для автоматизации", level=1)
    add_body_p(
        doc,
        "На основе карты покрытия из Дня 9 выбраны 7 реальных функций и методов ядра TaskPulse, содержавших непокрытые ветки "
        "(особенно auth/security.py — всего 68%, analytics.py — 87%, auth/service.py — 86%):",
    )
    fn_headers = ["ID", "Функция / метод", "Назначение", "Причина автоматизации"]
    fn_rows = [
        ("UT-01", "hash_password / verify_password (security.py)", "PBKDF2-хэширование и сравнение паролей", "Критичная функция безопасности; ранее модуль покрыт на 68%"),
        ("UT-02", "AuthService (authenticate, verify_role_access, is_session_valid)", "Проверка логина, срока токена и прав RBAC", "Высокий риск несанкционированного доступа при ошибке веток"),
        ("UT-03", "validate_optional_text / validate_number_range (validators.py)", "Проверка текстов и целых границ", "Много пограничных условий (None, max_len, integer_only)"),
        ("UT-04", "TaskService (set_wip_limit, get_task, save_task)", "Настройка WIP Тимлидом и доступ к хранилищу", "Непокрытые исключения PermissionDeniedError и NotFoundError"),
        ("UT-05", "TaskService (filter_tasks, move_task_status, assign_task)", "Фильтрация, переходы и назначение", "Проверка идемпотентности и ролевой блокировки OBSERVER"),
        ("UT-06", "calculate_task_progress / calculate_user_total_hours / burndown", "Аналитика прогресса, часов и Burndown", "Риски деления на ноль, перерасхода >100% и границ ёмкости"),
        ("UT-07", "TimeTrackingService (log_work, get_worklogs_by_task/user)", "Списание времени и выборки Worklog", "Граничные минуты 1..1440 и фильтрация записей по задачам/людям"),
    ]
    render_styled_table(doc, fn_headers, fn_rows, [0.55, 2.05, 1.9, 2.1])

    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "02_source_functions_day10.png"),
        "Рисунок 1 — Исходный код ключевых тестируемых функций (security.py и analytics.py)",
        width_in=6.0,
    )

    # 4. Настройка тестовой среды (Задание 2)
    add_header(doc, "4. Описание тестовой среды и настройка инструмента", level=1)
    add_body_p(
        doc,
        "В отдельной ветке Git feature/automated-testing выполнен переход от ручного задания PYTHONPATH к стандартизированной "
        "конфигурации тестирования: созданы файл pyproject.toml (с параметрами pythonpath = [\".\"], testpaths = [\"tests\"], "
        "branch = true для измерения ветвлений в coverage.py), список зависимостей requirements-dev.txt (pytest>=9.0.0, pytest-cov>=7.0.0) "
        "и каталог модульных тестов tests/unit/.",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "01_tests_structure_day10.png"),
        "Рисунок 2 — Структура каталога тестов, конфигурация pyproject.toml и .github/workflows/tests.yml",
        width_in=5.8,
    )

    # 5. Разработанные автоматические тесты (Задание 3)
    add_header(doc, "5. Разработанные модульные тесты (tests/unit/)", level=1)
    add_body_p(
        doc,
        "В трёх изолированных модулях (test_security_and_auth_unit.py, test_validation_and_tasks_unit.py, "
        "test_analytics_and_worklogs_unit.py) реализовано 20 именованных тест-кейсов (UT-01..UT-20, суммарно 28 тестовых "
        "прогонов с учётом @pytest.mark.parametrize). Каждый тест охватывает валидные данные, невалидный ввод, границы и исключения. "
        "Общее число автотестов в проекте выросло с 46 до 74.",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "03_unit_tests_code_day10.png"),
        "Рисунок 3 — Код разработанных модульных тестов (pytest + parametrize + raises)",
        width_in=6.0,
    )

    # 6. Результаты выполнения тестов (Задание 4)
    add_header(doc, "6. Результаты выполнения тестов (UNIT_TEST_REPORT.md)", level=1)
    ut_headers = ["ID", "Проверяемая функция / метод", "Ожидаемый результат", "Фактический результат", "Статус"]
    ut_rows = [
        ("UT-01", "hash_password + verify_password", "Границы 6 и 128 симв., разные соли", "Хэш 64 hex, verify == True", "Passed"),
        ("UT-02", "hash_password (5 невалидных прогонов)", "ValueError для '', '   ', int, 5, 129", "Во всех 5 случаях ValueError", "Passed"),
        ("UT-03", "verify_password", "False на чужой пароль и битую соль", "Безопасный возврат False", "Passed"),
        ("UT-04", "validate_email_format", "True на валидном; False на мусоре", "Точное соответствие bool", "Passed"),
        ("UT-05", "AuthService.register_user (роль)", "ValidationError на строковую роль", "Выброшен ValidationError", "Passed"),
        ("UT-06", "AuthService.authenticate", "Отказ на пробельном пароле и призраке", "ValidationError / AuthError", "Passed"),
        ("UT-07", "is_session_valid / get_user_by_username", "Проверка живого, пустого и чужого токена", "True / False / None точно", "Passed"),
        ("UT-08", "AuthService.verify_role_access", "Допуск LEAD, отказ DEVELOPER", "PermissionDeniedError на DEV", "Passed"),
        ("UT-09", "validate_optional_text", "None->'', границы 10/11 и не-str", "Совпало на 100%", "Passed"),
        ("UT-10", "validate_number_range", "Границы 0/100 ок; 3.5 и -1 -> ошибка", "ValidationError пойман", "Passed"),
        ("UT-11", "TaskService.set_wip_limit", "Разрешён LEAD; запрет DEV/неверн. статус", "Лимит=5, отказы по RBAC", "Passed"),
        ("UT-12", "TaskService.create_task (enum)", "ValidationError на строковый priority", "Выброшен ValidationError", "Passed"),
        ("UT-13", "TaskService.get_task / save_task", "TP-101 найден; 999 -> NotFoundError", "NotFoundError для призраков", "Passed"),
        ("UT-14", "move_task_status / assign_task", "Идемпотентность и запрет OBSERVER", "PermissionDeniedError ок", "Passed"),
        ("UT-15", "TaskService.filter_tasks", "Выборка CRITICAL и assignee_id=dev_2", "[TP-101] и [TP-102]", "Passed"),
        ("UT-16", "calculate_task_progress (5 прогонов)", "0%, 50%, cap 100%, 0 при est <= 0", "Все 5 прогонов точны", "Passed"),
        ("UT-17", "calculate_user_total_hours", "2.25 ч, 1.0 ч, 0.0 ч по сотрудникам", "Получено 2.25, 1.0, 0.0", "Passed"),
        ("UT-18", "calculate_sprint_burndown", "Пустой скоуп и границы 0.0..10000.0", "Выход -0.1 / 10000.1 -> отказ", "Passed"),
        ("UT-19", "TimeTrackingService.log_work", "Блокировка роли OBSERVER", "PermissionDeniedError", "Passed"),
        ("UT-20", "get_worklogs_by_task / by_user", "Фильтрация записей на границах 1 и 1440", "Точные списки ID", "Passed"),
    ]
    render_styled_table(doc, ut_headers, ut_rows, [0.55, 1.85, 1.75, 1.7, 0.75], highlight_col=4)

    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "04_pytest_run_success_day10.png"),
        "Рисунок 4 — Успешное выполнение полного тестового набора (74 passed за 5.71 с)",
        width_in=6.2,
    )

    # 7. Анализ покрытия кода (Задание 5)
    add_header(doc, "7. Анализ покрытия кода (COVERAGE_REPORT.md)", level=1)
    cov_headers = ["Метрика покрытия", "Фактическое значение", "Соотношение (покрыто / всего)", "Порог задания"]
    cov_rows = [
        ("Statements Coverage", "95.0%", "823 / 866 инструкций", ">= 60%"),
        ("Branches Coverage", "93.8%", "152 / 162 ветвлений", ">= 60%"),
        ("Functions Coverage (AST)", "98.8%", "81 / 82 функций и методов", ">= 60%"),
        ("Lines Coverage", "95.0%", "823 / 866 исполняемых строк", ">= 60%"),
    ]
    render_styled_table(doc, cov_headers, cov_rows, [1.85, 1.35, 2.1, 1.3], highlight_col=1)

    add_body_p(
        doc,
        "Ключевые доменные и сервисные модули (app.py, exceptions.py, validators.py, auth/security.py, auth/service.py, "
        "time_tracking/analytics.py и service.py) выведены на уровень 100.0% покрытия. Оставшиеся непокрытые участки "
        "объясняются объективно: в main.py (84.1%) не покрыта интерактивная консольная обёртка _cli_switch_user:242 и ветки "
        "input(), проверявшиеся вручную на Дне 9; в logger.py (83.3%) — ветвь консольного хендлера enable_console=True и "
        "редкий OSError при flush(); в validation.py:30 — недостижимый защитный guard после снижения min_value до 0.02 (кандидат "
        "на чистку на Дне 11). Целевой учебный порог 60% значительно превзойдён (итоговый индекс 94.8%).",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "05_coverage_report_day10.png"),
        "Рисунок 5 — Отчёт о покрытии кода по всем модулям и четырём метрикам",
        width_in=6.2,
    )

    # 8. Настройка и проверка GitHub Actions CI (Задания 6–7)
    add_header(doc, "8. Настройка CI в GitHub Actions и проверка отказа/успеха", level=1)
    add_body_p(
        doc,
        "Для автоматического запуска тестов в репозитории настроен файл .github/workflows/tests.yml (workflow 'Automated Tests'). "
        "Пайплайн срабатывает при push в ветки main, dev и feature/automated-testing, а также при Pull Request в main: "
        "выполняется checkout кода, настраивается Python 3.12 с кэшированием pip (requirements-dev.txt), ставятся зависимости "
        "и запускается команда pytest -v --cov=src --cov-branch --cov-report=term-missing.",
    )
    add_body_p(
        doc,
        "После отправки ветки feature/automated-testing (коммит ccc6a10) рабочий процесс на облачном раннере Ubuntu (GitHub Actions "
        "Run #1, ID 47134248787) автоматически стартовал и успешно завершился за 19 секунд со статусом Success (шаг 'test' выполнен за 13 с).",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "06_github_actions_green_day10.png"),
        "Рисунок 6 — Реальный успешный запуск GitHub Actions ('Automated Tests #1', статус Success)",
        width_in=6.0,
    )
    add_body_p(
        doc,
        "Для подтверждения способности CI-джоба ловить ошибки проведён эксперимент: ожидаемое значение в "
        "test_calculate_task_progress_variants_and_boundaries временно изменено с 50.0 на 99.0 и запущена точная CI-команда "
        "pytest -v --cov=src --cov-branch. Джоб завершился с кодом выхода 1 (FAILED: assert 50.0 == 99.0), что блокирует слияние "
        "битого кода. После возврата значения 50.0 повторный прогон подтвердил 74 passed (код 0) без сломанных тестов.",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "07_ci_failure_and_recovery_day10.png"),
        "Рисунок 7 — Демонстрация обнаружения сбоя тестом CI (exit code 1) и успешного восстановления (exit code 0)",
        width_in=6.2,
    )

    # 9. Контрольные вопросы (ровно 10 вопросов Дня 10)
    add_header(doc, "9. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Что такое автоматизированное тестирование?",
            "Автоматизированное тестирование — это выполнение тестовых сценариев и проверок результатов с помощью программных "
            "инструментов и тестового кода (без ручного кликания), что позволяет быстро повторять регрессию при каждом изменении.",
        ),
        (
            "2. Чем Unit Testing отличается от Integration Testing?",
            "Unit Testing (модульное) проверяет одну изолированную функцию или метод в отрыве от остальных компонентов. "
            "Integration Testing проверяет взаимодействие нескольких модулей и контрактов между ними (например, AuthService + TaskService в TaskPulseApp).",
        ),
        (
            "3. Для чего используется Vitest?",
            "Vitest — это современный инструмент и раннер модульного/интеграционного тестирования для проектов на JavaScript и TypeScript "
            "(нативный для Vite), обеспечивающий быстрое выполнение тестов, встроенные assertions и отчёты покрытия V8/Istanbul. В Python аналогичную роль выполняет pytest.",
        ),
        (
            "4. Что делают функции describe(), it() и expect()?",
            "В Vitest describe() группирует логически связанные тесты в один блок, it() (или test()) определяет конкретный тестовый случай, "
            "а expect() создаёт утверждение для сравнения фактического значения или исключения с ожидаемым с помощью матчеров (.toBe(), .toThrow()).",
        ),
        (
            "5. Что такое тестовый набор?",
            "Тестовый набор (Test Suite) — это структурированная совокупность тестов, объединённых по общему модулю, функции или цели проверки "
            "(например, класс TestSecurityCryptoUnit или каталог tests/unit/).",
        ),
        (
            "6. Что показывает Statement Coverage?",
            "Statement Coverage показывает процент выполненных исполняемых инструкций программы от их общего числа в исходном коде "
            "(в TaskPulse — 823 из 866 инструкций, или 95.0%).",
        ),
        (
            "7. Почему 100% покрытия кода не гарантирует отсутствие ошибок?",
            "Стопроцентный проход строк говорит лишь о том, что код выполнился, но не доказывает, что проверены все граничные комбинации "
            "данных, отсутствуют пропущенные требования спецификации, логические ошибки формул, гонки потоков или сбои внешней среды.",
        ),
        (
            "8. Что такое непрерывная интеграция?",
            "Непрерывная интеграция (Continuous Integration, CI) — практика разработки, при которой изменения кода регулярно объединяются в общий "
            "репозиторий и при каждой отправке автоматически запускаются сборка, линтеры и тесты для раннего обнаружения ошибок.",
        ),
        (
            "9. Для чего используется GitHub Actions?",
            "GitHub Actions — встроенная в GitHub платформа автоматизации и CI/CD, позволяющая запускать описанные в YAML-файлах (.github/workflows/) "
            "процессы тестирования, сборки и деплоя на облачных раннерах при событиях push и pull_request.",
        ),
        (
            "10. Почему важно проверять CI не только на успешном, но и на неуспешном выполнении?",
            "Негативная проверка доказывает, что пайплайн действительно запускает тесты и возвращает ненулевой код при сбое, а не проходит «вхолостую» "
            "зелёным из-за неверной конфигурации, пропущенных шагов или игнорирования ошибок.",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 10. Выводы
    add_header(doc, "10. Выводы по работе", level=1)
    add_body_p(
        doc,
        "На десятом дне производственной практики в проекте «TaskPulse» внедрена полноценная система автоматизированного тестирования и CI. "
        "Для Python-стека настроен pytest 9.2.0 и pytest-cov 7.1.0 (pyproject.toml, requirements-dev.txt), разработано 28 новых модульных "
        "прогонов в tests/unit/ по 7 ключевым функциональным областям. Все 74 автотеста проекта проходят успешно.",
    )
    add_body_p(
        doc,
        "Показатели покрытия кода существенно превысили целевой порог 60%: Statements — 95.0%, Branches — 93.8%, Functions — 98.8%, "
        "Lines — 95.0% (общий индекс 94.8%). Настроен пайплайн GitHub Actions (.github/workflows/tests.yml), подтверждён реальный успешный прогон "
        "на GitHub (#1, 19 с), а также проверено корректное обнаружение падения теста (exit code 1) с полным восстановлением сборки.",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-10-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет Дня 10 сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День10_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day10_report()
