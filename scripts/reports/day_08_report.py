"""
Генератор официального отчета по практике: День 8.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Разработка стратегии тестирования, тестовых сценариев и тест-кейсов».
"""

import ctypes
import os
import re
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


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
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


def add_callout(doc, text, title=""):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="94A3B8")
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, "F1F5F9")
    set_cell_margins(cell, top=105, bottom=105, left=155, right=155)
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
        set_cell_margins(cell, 85, 85, 90, 90)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(title)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(9.8)
        r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)

    for row_idx, row_vals in enumerate(rows_data, start=1):
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate(row_vals):
            cell = table.rows[row_idx].cells[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 70, 70, 85, 85)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(9.2)
            if col_idx == 0:
                r.bold = True
            if highlight_col is not None and col_idx == highlight_col:
                r.bold = True
                if any(ok in val for ok in ("Есть", "Высокий", "Успех", "Разрешён")):
                    r.font.color.rgb = RGBColor(16, 125, 85)
                elif any(bad in val for bad in ("Нет", "Запрещён", "Отказ")):
                    r.font.color.rgb = RGBColor(185, 28, 28)

    for row in table.rows:
        for idx, width_val in enumerate(col_widths_in):
            row.cells[idx].width = Inches(width_val)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def clean_md(text: str) -> str:
    """Убирает markdown-разметку для чистого рендеринга в Word."""
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    return text.replace("`", "").strip()


def parse_detailed_test_cases():
    """Читает все детальные тест-кейсы TC-01..TC-20 из docs/testing/TEST_CASES.md (SSOT)."""
    tc_path = os.path.join(BASE_DIR, "docs", "testing", "TEST_CASES.md")
    with open(tc_path, "r", encoding="utf-8") as f:
        content = f.read()

    marker = "## Детальное описание тест-кейсов"
    pos = content.find(marker)
    body = content[pos:] if pos != -1 else content
    sections = re.split(r"\n### (TC-\d+\..+?)\n", body)

    cases = []
    for i in range(1, len(sections), 2):
        title = clean_md(sections[i])
        raw_lines = [ln for ln in sections[i + 1].splitlines() if ln.strip() and not ln.strip().startswith("---")]
        cleaned = "\n".join(clean_md(ln) for ln in raw_lines)
        cases.append((title, cleaned))
    return cases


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
        "День 8. Разработка стратегии тестирования, тестовых сценариев и тест-кейсов\n\n"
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


def build_day8_report():
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.79)
        section.bottom_margin = Inches(0.79)
        section.left_margin = Inches(1.18)
        section.right_margin = Inches(0.59)

    print("[*] Формирование титульного листа Дня 8...")
    build_title_page(doc)

    # 1. Цель и задачи работы
    add_header(doc, "1. Цель и задачи работы", level=1)
    add_body_p(
        doc,
        "Изучение видов, уровней и методов проектирования тестирования ПО, разработка "
        "тестовой стратегии, тестовых сценариев, подробных тест-кейсов и оценка тестового покрытия "
        "для проекта «TaskPulse».",
        bold_prefix="Тема дня: ",
    )
    add_body_p(
        doc,
        "Разработать полноценный комплект документации по тестированию собственного проекта, "
        "определить перечень тестируемых компонентов с учётом реального состояния разработки, "
        "подготовить воспроизводимые тест-кейсы, распределить приоритеты, применить методы тест-дизайна, "
        "построить матрицу трассируемости и подготовить тестовую среду к ручному тестированию на Дне 9.",
        bold_prefix="Цель работы: ",
    )

    # 2. Теоретическая часть
    add_header(doc, "2. Теоретическая часть (с примерами из проекта TaskPulse)", level=1)

    add_header(doc, "2.1. Уровни тестирования", level=2)
    add_body_p(
        doc,
        "Проверка отдельных изолированных функций, валидаторов и классов без внешних зависимостей. "
        "В TaskPulse: проверка чистых функций create_task(), is_wip_limit_exceeded(), валидаторов "
        "validate_email_address() и иерархии DomainError (tests/test_domain_contracts.py, test_modules_day4.py).",
        bold_prefix="1) Модульное (Unit Testing): ",
    )
    add_body_p(
        doc,
        "Проверка взаимодействия модулей между собой. В TaskPulse: связка AuthService <-> TaskService "
        "<-> TimeTrackingService через фасад TaskPulseApp — например, валидация существования исполнителя "
        "в assign_ticket() и пересчёт remaining_minutes/completion_rate (tests/test_integration_day5.py).",
        bold_prefix="2) Интеграционное (Integration Testing): ",
    )
    add_body_p(
        doc,
        "Проверка всей собранной системы целиком на соответствие функциональным и системным требованиям. "
        "В TaskPulse: сквозной прогон единой точки входа src/main.py в режимах --demo и --interactive "
        "с одновременной записью событий в application.log.",
        bold_prefix="3) Системное (System Testing): ",
    )
    add_body_p(
        doc,
        "Финальная проверка готовности продукта к практическому использованию с точки зрения требований "
        "заказчика и пользователя (покрытие FR-01..FR-12, отсутствие необработанных сбоев, удобство CLI).",
        bold_prefix="4) Приёмочное (Acceptance Testing): ",
    )

    add_header(doc, "2.2. Виды тестирования", level=2)
    add_body_p(
        doc,
        "В проекте применяются: функциональное тестирование (позитивные и негативные проверки создания "
        "тикета TP-XXX, Kanban-переходов, списания времени); нефункциональное тестирование (маскировка паролей "
        "и токенов в application.log маркером ***REDACTED***, контроль прав OBSERVER, юзабилити меню CLI и "
        "локальное время отклика); дымовое (Smoke Testing — быстрый запуск python -m src.main --demo после "
        "правок); регрессионное (прогон 42 тестов pytest после рефакторинга и устранения BUG-001..BUG-004); "
        "исследовательское (свободные ручные попытки обхода ограничений и нестандартного ввода в CLI).",
    )

    add_header(doc, "2.3. Методы тестирования", level=2)
    add_body_p(
        doc,
        "Тестирование без опоры на устройство кода, только через внешний интерфейс и контракты ввода-вывода. "
        "Пример в TaskPulse: ввод некорректных команд и строк в интерактивном меню 1..6 CLI --interactive.",
        bold_prefix="Black Box (чёрный ящик): ",
    )
    add_body_p(
        doc,
        "Проектирование проверок на основе внутреннего кода, условий ветвлений и циклов. Пример в TaskPulse: "
        "тестирование пограничных условий round(valid_hours * 60) < 1 в validation.py и контроль отчёта покрытия pytest --cov=src.",
        bold_prefix="White Box (белый ящик): ",
    )
    add_body_p(
        doc,
        "Сочетание внешнего пользовательского сценария со знанием внутренней архитектуры. Пример: выполнение "
        "операций в CLI с параллельной проверкой записей [taskpulse.tasks] / ***REDACTED*** в файле application.log.",
        bold_prefix="Grey Box (серый ящик): ",
    )

    add_header(doc, "2.4. Методы проектирования тестов", level=2)
    add_body_p(
        doc,
        "1) Классы эквивалентности — деление поля email или title на допустимые и недопустимые группы; "
        "2) Анализ граничных значений — проверка стыков 0.01/0.02 ч, 0/1/1440/1441 мин и 3-й/4-й задачи при WIP=3; "
        "3) Таблицы принятия решений — комбинации условий в TimeTrackingService.log_work (роль, длительность, наличие задачи, статус != DONE); "
        "4) Переходы состояний — граф VALID_STATUS_TRANSITIONS от BACKLOG до DONE и допустимый возврат Reopen.",
    )

    # 3. Задание 1. Анализ проекта
    add_header(doc, "3. Анализ текущего состояния проекта TaskPulse перед тестированием", level=1)
    add_body_p(
        doc,
        "Перед составлением тестовой стратегии был проведён аудит фактического состояния кода на Дне 8. "
        "На текущий момент реализованы и работают доменные контракты, валидаторы, 9 классов исключений DomainError, "
        "система логирования application.log, модули auth, tasks, time_tracking, фасад TaskPulseApp (src/app.py) и "
        "консольный клиент (src/main.py). Бизнес-процесс ядра: аутентификация -> создание тикета TP-XXX в BACKLOG -> "
        "движение по Kanban с контролем WIP -> учёт времени -> расчёт Burndown-аналитики. При этом Web React UI "
        "(src/client/types/index.ts), HTTP REST API (src/server/api/routes.py), Git Webhooks (src/server/webhooks/) и "
        "подключение PostgreSQL находятся на стадии архитектурных заготовок.",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "diagrams", "project_tree_day8.png"),
        "Рисунок 1 — Фактическая структура проекта TaskPulse с каталогом тестовой документации docs/testing/",
        width_in=5.5,
    )

    p1_headers = ["Модуль", "Функция / метод", "Возможная проблема / риск", "Приоритет"]
    p1_rows = [
        ("Аутентификация (auth)", "Вход пользователя (login / authenticate)", "Неверная проверка PBKDF2-хэша, падение на пустом/пробельном пароле, утечка секрета в лог", "Высокий"),
        ("Пользователи (auth)", "Регистрация (register_user) и TTL сессии", "Повторная регистрация дубликата username/email, пропуск просроченного токена", "Высокий"),
        ("Управление ролями (RBAC)", "Разграничение прав доступа UserRole", "Выполнение мутаций или смена WIP-лимита от имени роли OBSERVER / DEVELOPER", "Высокий"),
        ("Задачи (tasks)", "Создание тикета (create_task / 2.Создать)", "Принятие пустого названия, NaN/Inf/bool или субминутной оценки < 0.02 ч, сбой ключа TP-XXX", "Высокий"),
        ("Kanban и WIP (tasks)", "Смена статуса (move_task_status / 3.Статус)", "Прямой скачок BACKLOG -> DONE, превышение WIP (IN_PROGRESS > 3, CODE_REVIEW > 2), сбой на TP-999", "Высокий"),
        ("Диспетчеризация (app/tasks)", "Назначение исполнителя (assign_ticket)", "Привязка несуществующего user_id без проверки в AuthService (призрачный исполнитель)", "Средний"),
        ("Учёт времени (time_tracking)", "Списание времени (log_work / 4.Время)", "Отрицательное или > 1440 мин списание, учёт времени на закрытую задачу (DONE), отрицательный остаток", "Высокий"),
        ("Аналитика (analytics)", "Расчёт Burndown (5.Burndown) и filter_tickets", "Смешивание потраченных часов с процентом закрытия DONE, ошибка поиска при description=None", "Средний"),
        ("Логирование и CLI (logger/main)", "Запись application.log и ввод команд CLI", "Попадание пароля/токена в журнал без маскировки, вылет меню при нечисловом вводе в input()", "Высокий"),
    ]
    render_styled_table(doc, p1_headers, p1_rows, [1.3, 1.8, 2.65, 0.85], highlight_col=3)

    # 4. Задание 2. Стратегия тестирования
    add_header(doc, "4. Стратегия тестирования (TEST_STRATEGY.md)", level=1)
    add_body_p(
        doc,
        "Полный текст стратегии оформлен в репозитории в файле docs/testing/TEST_STRATEGY.md. Документ строго "
        "соответствует реальному состоянию кодовой базы v1.0.0 и включает все 10 обязательных разделов.",
    )
    strat_headers = ["Раздел стратегии", "Краткое содержание применительно к текущему состоянию TaskPulse"]
    strat_rows = [
        ("1. Цель тестирования", "Подтвердить корректность ядра TaskPulseApp, валидаторов, исключений, логирования и CLI (main.py) перед ручным прогоном (День 9) без регрессий."),
        ("2. Объект тестирования", "Локальный комплекс TaskPulse v1.0.0 на Python 3.12 (CLI --demo / --interactive + модули src/domain, src/modules, src/infrastructure, src/app.py)."),
        ("3. Модули In Scope", "contracts.py, exceptions.py, validators.py, logger.py, auth (security/service), tasks (validation/service), time_tracking (analytics/service), TaskPulseApp, main.py."),
        ("4. Исключения (Out of Scope)", "Web React UI (только index.ts), REST HTTP API (заглушка routes.py), PostgreSQL/бэкапы (хранение in-memory), Git Webhooks (пусто, FR-09), подзадачи (FR-04), CRUD спринтов (FR-08 — нет SprintService). Отдельные API-методы (register_user, assign_ticket, filter_tickets) проверяются через Python-консоль, т.к. не вынесены в цифровое меню CLI."),
        ("5. Уровни тестирования", "Модульное (pytest), Интеграционное (TaskPulseApp), Системное (CLI --demo/--interactive + application.log), Приёмочное (FR/NFR)."),
        ("6. Виды тестирования", "Функциональное (позитив/негатив), Smoke (--demo), Регрессионное (42 теста pytest), Безопасность (PBKDF2/RBAC/маскирование), Юзабилити CLI, Исследовательское."),
        ("7. Методы и тест-дизайн", "Black/Grey/White Box + Классы эквивалентности, Граничные значения, Таблица принятия решений, Переходы состояний Kanban."),
        ("8. Требования к среде", "Windows/Linux, Python 3.12, pytest 9.x + pytest-cov, PYTHONPATH='.', изолированный перезапуск in-memory, чистый application.log, авто-пользователь admin/admin12345 в CLI."),
        ("9. Критерии успеха (Pass)", "100% прохождение высоких кейсов, 42/42 pytest без падений (покрытие >=80%), отсутствие Traceback в CLI, корректные коды DomainError и маскировка ***REDACTED*** в логе."),
        ("10. Критерии завершения (Exit)", "Выполнены 100% кейсов TC-01..TC-20 на Дне 9, закрыты Blocker/Critical дефекты, заполнены отчёты о дефектах и актуализирована матрица трассируемости."),
    ]
    render_styled_table(doc, strat_headers, strat_rows, [1.85, 4.75])
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "diagrams", "docs_testing_preview_day8.png"),
        "Рисунок 2 — Сгенерированный комплект документации тестирования в каталоге docs/testing/",
        width_in=6.1,
    )

    # 5. Задание 3. Тестовые сценарии
    add_header(doc, "5. Тестовые сценарии (TEST_SCENARIOS.md)", level=1)
    add_body_p(
        doc,
        "На основе функциональных и нефункциональных требований разработаны 16 тестовых сценариев "
        "(8 позитивных и 8 негативных/граничных), охватывающих все работающие подсистемы приложения.",
    )
    ts_headers = ["ID", "Название сценария", "Ожидаемый результат", "Требования", "Приоритет"]
    ts_rows = [
        ("TS-01", "Регистрация пользователя с корректными данными", "Создан User, email в нижнем регистре, PBKDF2-хэш пароля", "FR-01, NFR-02", "Высокий"),
        ("TS-02", "Отклонение дубликатов и невалидных данных при регистрации", "ConflictError при повторе логина/email; ValidationError при ошибке формата", "FR-01", "Высокий"),
        ("TS-03", "Успешная аутентификация (CLI 6.Вход и API)", "Активирована AuthSession с токеном и TTL, вход выполнен", "FR-02", "Высокий"),
        ("TS-04", "Отказ входа при неверном пароле, призраке или истёкшем TTL", "AuthenticationError / PermissionDeniedError, сессия сброшена", "FR-02", "Высокий"),
        ("TS-05", "Контроль ролевых ограничений доступа (RBAC)", "Роли OBSERVER запрещены мутации; смена WIP только LEAD/ADMIN", "FR-02, 05, 06, 12", "Высокий"),
        ("TS-06", "Создание задачи в бэклоге с генерацией ключа TP-XXX", "Тикет создан в BACKLOG, ключ TP-101.., задан remaining_minutes", "FR-03", "Высокий"),
        ("TS-07", "Валидация некорректных параметров создания задачи", "VALIDATION_ERROR или [ОШИБКА ВВОДА] при пустом названии/плохой оценке", "FR-03", "Высокий"),
        ("TS-08", "Просмотр Kanban и переходы BACKLOG -> TODO -> ... -> DONE", "Карточки отображаются в колонках, корректные переходы и Reopen", "FR-05", "Высокий"),
        ("TS-09", "Блокировка недопустимых переходов и поиск TP-999", "INVALID_STATUS_TRANSITION для BACKLOG->DONE; NOT_FOUND для TP-999", "FR-05", "Высокий"),
        ("TS-10", "Контроль WIP-лимитов колонок IN_PROGRESS (3) и CODE_REVIEW (2)", "Блокировка сверхлимитного перевода с WIP_LIMIT_EXCEEDED", "FR-12", "Высокий"),
        ("TS-11", "Назначение исполнителя и проверка существования user_id", "Валидный dev закреплён; при несуществующем id — NotFoundError", "FR-06", "Средний"),
        ("TS-12", "Списание времени (4.Время) и пересчёт остатка", "Создан Worklog, вырос spent_minutes, снизился remaining_minutes >= 0", "FR-07", "Высокий"),
        ("TS-13", "Граничные минуты списания и запрет списания в DONE", "Отказ при 0 / 1441 / в DONE (STATE_CONFLICT)", "FR-07", "Высокий"),
        ("TS-14", "Расчёт аналитики Burndown (5.Burndown) и filter_tickets", "Верные completion_rate / effort_rate и точная фильтрация задач", "FR-10, FR-11", "Средний"),
        ("TS-15", "Протоколирование в application.log и маскирование секретов", "Записи INFO..ERROR без открытых паролей/токенов (***REDACTED***)", "NFR-02, NFR-10", "Высокий"),
        ("TS-16", "Smoke --demo, неизвестная команда меню CLI и 0.Выход", "5 сценариев PASS, устойчивость меню на '99', чистый exit code 0", "NFR-07, NFR-10", "Средний"),
    ]
    render_styled_table(doc, ts_headers, ts_rows, [0.55, 2.05, 2.25, 0.95, 0.8], highlight_col=4)

    # 6. Задание 4. Подробные тест-кейсы
    add_header(doc, "6. Подробные тест-кейсы (TEST_CASES.md)", level=1)
    add_body_p(
        doc,
        "На основании сценариев составлены 20 воспроизводимых тест-кейсов (TC-01..TC-20) для непосредственного "
        "ручного прогона в CLI (14 кейсов) и через Python API (6 кейсов для функций, не выведенных в цифровое меню).",
    )
    tc_summary_headers = ["ID", "Название тест-кейса", "Сценарий", "Способ", "Приоритет"]
    tc_summary_rows = [
        ("TC-01", "Дымовая проверка запуска автоматического E2E-демо", "TS-16", "CLI --demo", "Высокий"),
        ("TC-02", "Повторная аутентификация администратора в CLI (6.Вход)", "TS-03", "CLI", "Высокий"),
        ("TC-03", "Отказ входа при неверном пароле, призраке и пустом пароле", "TS-04", "CLI", "Высокий"),
        ("TC-04", "Регистрация, нормализация email и отказ на дубликатах", "TS-01, TS-02", "Python API", "Высокий"),
        ("TC-05", "Истёкший токен сессии (TTL) и запрет действий роли OBSERVER", "TS-04, TS-05", "Python API", "Высокий"),
        ("TC-06", "Создание новой задачи TP-101 и проверка на Kanban-доске", "TS-06, TS-08", "CLI", "Высокий"),
        ("TC-07", "Валидация пустого и слишком короткого названия задачи (< 3 симв.)", "TS-07", "CLI", "Высокий"),
        ("TC-08", "Граничная валидация оценки (0.01, 0.02, 1000.01 и текст 'много')", "TS-07", "CLI", "Высокий"),
        ("TC-09", "Полный цикл переходов по Kanban до DONE и возврат Reopen", "TS-08", "CLI", "Высокий"),
        ("TC-10", "Блокировка скачка BACKLOG -> DONE и поиск ключа TP-999", "TS-09", "CLI", "Высокий"),
        ("TC-11", "Контроль WIP-лимита IN_PROGRESS (3 допустимы, 4-я — отказ)", "TS-10", "CLI", "Высокий"),
        ("TC-12", "WIP-лимит CODE_REVIEW (2) и запрет set_wip_limit для DEVELOPER", "TS-05, TS-10", "CLI / API", "Средний"),
        ("TC-13", "Назначение исполнителя assign_ticket и отказ при неизвестном user_id", "TS-11", "Python API", "Средний"),
        ("TC-14", "Списание времени (90 и 180 мин) и пересчёт remaining_minutes", "TS-12", "CLI", "Высокий"),
        ("TC-15", "Граничная проверка длительности списания (0, -15, 1, 1440, 1441, текст)", "TS-13", "CLI", "Высокий"),
        ("TC-16", "Запрет списания рабочего времени на задачу в статусе DONE", "TS-13", "CLI", "Высокий"),
        ("TC-17", "Расчёт Burndown: разделение completion_rate и effort_rate", "TS-14", "CLI", "Средний"),
        ("TC-18", "Фильтрация задач по статусу, приоритету, исполнителю и тексту", "TS-14", "Python API", "Средний"),
        ("TC-19", "Запись событий в application.log и маскирование ***REDACTED***", "TS-15", "CLI + лог", "Высокий"),
        ("TC-20", "Реакция CLI на неизвестную команду '99' и штатный выход 0.Выход", "TS-16", "CLI", "Низкий"),
    ]
    render_styled_table(doc, tc_summary_headers, tc_summary_rows, [0.55, 3.35, 0.85, 1.0, 0.85], highlight_col=4)

    add_header(doc, "6.1. Подробное пошаговое описание тест-кейсов (TC-01 – TC-20)", level=2)
    for tc_title, tc_body in parse_detailed_test_cases():
        add_callout(doc, tc_body, title=tc_title)

    # 7. Задание 5. Методы тест-дизайна
    add_header(doc, "7. Применение методов тест-дизайна к проекту (TEST_DESIGN.md)", level=1)

    add_header(doc, "7.1. Классы эквивалентности — AuthService.register_user", level=2)
    add_body_p(
        doc,
        "Входные данные регистрации (username 3..50, email RFC-формат 5..120, password 6..128 непробельный) "
        "разбиты на классы, внутри которых валидатор ведёт себя однотипно (достаточно 1 представителя от класса).",
    )
    ep_headers = ["Поле", "Класс эквивалентности", "Тип", "Тестовые данные", "Ожидаемый результат"]
    ep_rows = [
        ("username", "Строка 3..50 символов (с пробелами по краям)", "Валидный", "\"  elena_dev  \"", "Нормализуется в \"elena_dev\", успех"),
        ("username", "Короче 3 символов после обрезки или пусто", "Невалидный", "\"ab\" / \"   \"", "ValidationError (VALIDATION_ERROR)"),
        ("email", "Валидный email в смешанном регистре", "Валидный", "\"Pavel.Dev@TaskPulse.IO\"", "Сохраняется в нижнем регистре"),
        ("email", "Отсутствие @ или доменной зоны", "Невалидный", "\"not-an-email\"", "ValidationError (некорректный email)"),
        ("password", "Строка >= 6 символов (не только пробелы)", "Валидный", "\"Pass_2026!\"", "Принимается, хэш PBKDF2-HMAC-SHA256"),
        ("password", "Строка >= 6 одних пробелов или не str", "Невалидный", "\"      \" / None", "ValidationError (запрет пробельного пароля)"),
    ]
    render_styled_table(doc, ep_headers, ep_rows, [0.85, 1.75, 0.8, 1.4, 1.8])

    add_header(doc, "7.2. Анализ граничных значений — Оценка часов, длительность списания и WIP", level=2)
    add_body_p(
        doc,
        "Проверка критических стыков: оценка трудоёмкости [0.02; 1000.0] (защита от субминутной погрешности BUG-002), "
        "списание времени [1; 1440] мин и заполнение колонки IN_PROGRESS (лимит 3).",
    )
    bva_headers = ["Параметр", "Граница", "Значение", "Тип", "Ожидаемый результат"]
    bva_rows = [
        ("estimated_hours", "Субминутная (ниже 0.02)", "0.01", "Невалидный", "ValidationError (диапазон 0.02..1000.0)"),
        ("estimated_hours", "Нижняя граница", "0.02", "Валидный", "Создана задача (1 мин)"),
        ("estimated_hours", "Верхняя граница", "1000.0 / 1000.01", "Валид / Невалид", "1000.0 — Успех; 1000.01 — ValidationError"),
        ("estimated_hours", "Спецтипы", "True / float('nan')", "Невалидный", "ValidationError (запрет bool / NaN)"),
        ("duration_minutes", "Ниже минимума и минимум", "0 / 1", "Невалид / Валид", "0 — ValidationError; 1 — Worklog создан"),
        ("duration_minutes", "Максимум и превышение", "1440 / 1441", "Валид / Невалид", "1440 — Успех; 1441 — ValidationError"),
        ("WIP IN_PROGRESS", "Порог колонки (лимит 3)", "3-я vs 4-я задача", "Валид / Невалид", "3-я переводится; 4-я -> WipLimitExceededError"),
    ]
    render_styled_table(doc, bva_headers, bva_rows, [1.2, 1.5, 1.15, 0.95, 1.8])

    add_header(doc, "7.3. Таблица принятия решений — TimeTrackingService.log_work", level=2)
    add_body_p(
        doc,
        "Операция списания времени зависит от комбинации четырёх условий: C1 (роль != OBSERVER), "
        "C2 (минуты 1..1440), C3 (задача найдена), C4 (статус != DONE). Выбрана для исключения пропуска конфликтов.",
    )
    dt_headers = ["Правило", "C1 (!OBSERVER)", "C2 (1..1440 мин)", "C3 (Найдена)", "C4 (!= DONE)", "Итог / Действие системы"]
    dt_rows = [
        ("R1", "False", "Любое", "Любое", "Любое", "Отказ: PermissionDeniedError (TC-05)"),
        ("R2", "True", "False", "Любое", "Любое", "Отказ: ValidationError (TC-15)"),
        ("R3", "True", "True", "False", "Любое", "Отказ: NotFoundError (задача не найдена)"),
        ("R4", "True", "True", "True", "False (DONE)", "Отказ: ConflictError [STATE_CONFLICT] (TC-16)"),
        ("R5", "True", "True", "True", "True", "Успех: создан Worklog, обновлён остаток (TC-14)"),
    ]
    render_styled_table(doc, dt_headers, dt_rows, [0.65, 1.0, 1.05, 0.95, 0.95, 2.0], highlight_col=5)

    add_header(doc, "7.4. Тестирование переходов состояний — Граф Kanban (VALID_STATUS_TRANSITIONS)", level=2)
    st_headers = ["Тест", "Из статуса", "В статус", "Условие / Допустимость", "Ожидаемый результат"]
    st_rows = [
        ("ST-01..04", "BACKLOG -> TODO -> IN_PROGRESS -> CODE_REVIEW", "DONE", "Разрешён (при наличии мест в WIP)", "Статус последовательно обновляется до DONE (TC-09)"),
        ("ST-05", "DONE", "IN_PROGRESS", "Разрешён (возврат Reopen при дефекте)", "Задача возвращается в работу (TC-09)"),
        ("ST-06", "BACKLOG", "DONE", "Запрещён графом переходов", "InvalidStatusTransitionError (TC-10)"),
        ("ST-07", "DONE", "BACKLOG", "Запрещён графом переходов", "InvalidStatusTransitionError"),
    ]
    render_styled_table(doc, st_headers, st_rows, [0.8, 1.75, 1.0, 1.55, 1.5], highlight_col=3)

    # 8. Задание 6. Матрица трассируемости
    add_header(doc, "8. Матрица трассируемости требований (TRACEABILITY_MATRIX.md)", level=1)
    rtm_headers = ["ID", "Требование проекта", "Сценарии", "Тест-кейсы", "Покрытие", "Комментарий / Предлагаемый доп. тест"]
    rtm_rows = [
        ("FR-01", "Регистрация и профиль", "TS-01, TS-02", "TC-04", "Есть", "Работает в AuthService; вынести команду регистрации в CLI"),
        ("FR-02", "Аутентификация и RBAC", "TS-03..05", "TC-02, 03, 05, 12", "Есть", "Полное покрытие CLI + Python API"),
        ("FR-03", "Создание задач (TP-XXX)", "TS-06, TS-07", "TC-06, 07, 08", "Есть", "Полное покрытие CLI"),
        ("FR-04", "Декомпозиция (Subtasks/DoD)", "—", "—", "Нет", "Не реализовано в коде. Предложен сценарий TS-17 (Subtasks/DoD)"),
        ("FR-05", "Kanban и переходы статусов", "TS-05, 08, 09", "TC-05, 06, 09, 10", "Есть", "Ядро и CLI покрыты; Drag-and-Drop Web UI отложен"),
        ("FR-06", "Диспетчеризация (Assignee)", "TS-05, TS-11", "TC-13", "Есть", "Покрыто в API assign_ticket; добавить контроль лимита 40ч/нед"),
        ("FR-07", "Учёт трудозатрат (Worklog)", "TS-12, TS-13", "TC-14, 15, 16", "Есть", "Полное покрытие (включая запрет списания в DONE)"),
        ("FR-08", "Управление спринтами", "—", "—", "Нет", "В contracts.py есть Sprint, но нет SprintService CRUD. Предложен TS-18"),
        ("FR-09", "Git Webhook интеграция", "—", "—", "Нет", "Каталог webhooks/ пуст. Предложен TS-19 после запуска HTTP-слоя"),
        ("FR-10", "Фильтрация и поиск задач", "TS-14", "TC-18", "Есть", "Покрыто в API filter_tickets; вынести поиск в меню CLI"),
        ("FR-11", "Аналитика и Burndown", "TS-14", "TC-17", "Есть", "Полное покрытие расчётов в CLI (5.Burndown)"),
        ("FR-12", "Контроль WIP-лимитов", "TS-05, TS-10", "TC-11, 12", "Есть", "Полное покрытие (IN_PROGRESS=3, CODE_REVIEW=2)"),
    ]
    render_styled_table(doc, rtm_headers, rtm_rows, [0.55, 1.4, 0.8, 0.9, 0.65, 2.3], highlight_col=4)

    # 9. Задание 7. Оценка тестового покрытия
    add_header(doc, "9. Расчёт и анализ тестового покрытия", level=1)
    add_body_p(
        doc,
        "Расчёт процента покрытия функциональных требований выполнен по формуле: "
        "Coverage = (N_covered / N_total) * 100%, где N_total = 12 (требования FR-01..FR-12), "
        "а N_covered = 9 (требования, обеспеченные сценариями TS-01..TS-16): "
        "Coverage = (9 / 12) * 100% = 75.0%.",
    )
    add_body_p(
        doc,
        "Важно различать метрики: покрытие требований (75.0%) не равно покрытию исходного кода "
        "(91% по отчёту pytest --cov=src). Высокое покрытие кода (771 из 846 строк) отражает полноту "
        "модульных проверок уже написанного ядра, но 3 требования спецификации (FR-04, FR-08, FR-09) "
        "остаются непокрытыми, поскольку их программные сервисы ещё не реализованы на этапе Дня 8. "
        "Для доведения покрытия требований до 100% запланированы: разработка Subtasks/DoD (TS-17), "
        "SprintService (TS-18), Git Webhooks (TS-19) и вывод API-операций (register/assign/filter) в меню CLI.",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "diagrams", "test_coverage_chart_day8.png"),
        "Рисунок 3 — Сравнение покрытия функциональных требований (75.0%) и покрытия кода (91%)",
        width_in=6.2,
    )

    # 10. Подготовка среды к Дню 9 и Git
    add_header(doc, "10. Подготовка тестовой среды к Дню 9 и фиксация в Git", level=1)
    add_body_p(
        doc,
        "Для проведения ручного тестирования на следующем этапе практики подготовлены: утверждённый перечень "
        "20 тест-кейсов в docs/testing/TEST_CASES.md, наборы валидных/невалидных/граничных данных, приоритеты, "
        "список критически важных функций (авторизация и сессии, создание TP-XXX, WIP-лимиты, граф Kanban, списание "
        "времени и блокировка DONE, маскирование секретов), а также проверена работоспособность тестового стенда "
        "(42/42 pytest, успешный Smoke-прогон --demo) и выполнена фиксация документов в Git.",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "diagrams", "test_env_ready_day8.png"),
        "Рисунок 4 — Подтверждение готовности тестовой среды перед Днём 9 (pytest 42/42 и Smoke CLI --demo)",
        width_in=6.0,
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "diagrams", "git_commit_day8_screenshot.png"),
        "Рисунок 5 — Фиксация комплекта тестовой документации в репозитории Git (docs: add testing strategy and test cases)",
        width_in=6.0,
    )

    # 11. Контрольные вопросы (ровно 10 вопросов из ТЗ Дня 8)
    add_header(doc, "11. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Чем тестовый сценарий отличается от тест-кейса?",
            "Тестовый сценарий (TS) кратко описывает высокоуровневую ситуацию или цель проверки («что проверить», "
            "например: «Блокировка списания в статус DONE»). Тест-кейс (TC) детализирует сценарий до воспроизводимой "
            "инструкции («как проверить»): задаёт предусловия, точные тестовые данные, нумерованные шаги и конкретный "
            "ожидаемый результат.",
        ),
        (
            "2. В чём разница между модульным и интеграционным тестированием?",
            "Модульное тестирование (Unit) проверяет изолированную единицу кода (один метод или функцию, например "
            "is_wip_limit_exceeded) независимо от остальной системы. Интеграционное тестирование проверяет корректность "
            "совместной работы нескольких модулей и контрактов между ними (например, вызов assign_ticket из TaskPulseApp, "
            "где AuthService валидирует пользователя перед записью в TaskService).",
        ),
        (
            "3. Для чего используется регрессионное тестирование?",
            "Регрессионное тестирование выполняется после внесения исправлений (например, после фикса багов Дня 6 или "
            "добавления новых исключений Дня 7), чтобы убедиться, что новые изменения не сломали ранее работавший функционал.",
        ),
        (
            "4. Что такое классы эквивалентности?",
            "Метод тест-дизайна, при котором область возможных входных данных делится на непересекающиеся группы "
            "(классы), обрабатываемые системой одинаково (например, валидные названия длиной 3..200 символов, слишком "
            "короткие 1..2 и пустые). Из каждого класса выбирается один представитель, что сокращает число лишних проверок.",
        ),
        (
            "5. Для чего применяется анализ граничных значений?",
            "Для выявления дефектов на границах допустимых диапазонов, где программисты чаще всего допускают ошибки "
            "(< вместо <=, ошибки округления). В TaskPulse это проверка оценок 0.01 / 0.02 / 1000.0 / 1000.01 ч и "
            "длительности списания 0 / 1 / 1440 / 1441 мин.",
        ),
        (
            "6. Чем Black Box отличается от White Box?",
            "При тестировании Black Box («чёрный ящик») проверяющий знает только спецификацию, входные данные и "
            "ожидаемый отклик интерфейса, не опираясь на код (ручные проверки CLI). При White Box («белый ящик») тесты "
            "строятся с учётом структуры кода, ветвей if/else и метрик покрытия строк (pytest --cov=src).",
        ),
        (
            "7. Что такое приоритет тест-кейса?",
            "Показатель важности и срочности выполнения проверки (Высокий, Средний, Низкий), определяющий очередность "
            "прогона при нехватке времени и степень влияния проверяемой функции на ключевые бизнес-процессы (авторизация, "
            "WIP-лимиты, учёт времени имеют высокий приоритет).",
        ),
        (
            "8. Для чего нужна матрица трассируемости?",
            "Матрица трассируемости (RTM) связывает каждое требование спецификации (FR/NFR) с тестовыми сценариями и "
            "кейсами. Она позволяет наглядно выявить непокрытые требования, обосновать полноту тестирования и отследить, "
            "какие тесты нужно обновить при изменении требования.",
        ),
        (
            "9. Почему 100% покрытия требований не гарантирует отсутствие ошибок?",
            "Покрытие требований фиксирует лишь сам факт наличия хотя бы одного теста на каждую заявленную функцию, но не "
            "охватывает все комбинации входных данных, граничные сбои, гонки состояний, утечки ресурсов, ошибки окружения "
            "и дефекты реализации, не описанные явно в спецификации.",
        ),
        (
            "10. По каким критериям можно считать тестирование завершённым?",
            "Выполнены 100% запланированных тест-кейсов, достигнут заданный уровень покрытия, отсутствуют открытые "
            "критические/блокирующие дефекты (Blocker/Critical), все найденные баги задокументированы, пройден "
            "регрессионный тест-план и оформлен итоговый отчёт.",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 12. Выводы
    add_header(doc, "12. Выводы по работе", level=1)
    add_body_p(
        doc,
        "В рамках восьмого дня практики подготовлен полный, честный и практически применимый комплект документации "
        "по тестированию проекта «TaskPulse» в каталоге docs/testing/: стратегия тестирования (TEST_STRATEGY.md), "
        "16 тестовых сценариев (TEST_SCENARIOS.md), 20 воспроизводимых тест-кейсов (TEST_CASES.md), таблицы "
        "применения 4 методов тест-дизайна (TEST_DESIGN.md) и матрица трассируемости (TRACEABILITY_MATRIX.md).",
    )
    add_body_p(
        doc,
        "Фактическое покрытие функциональных требований спецификации (FR-01..FR-12) составило 75.0% (9 из 12 "
        "требований — 100% среди реализованных в ядре/CLI функций; 3 требования — FR-04, FR-08, FR-09 — обоснованно "
        "оставлены вне текущего скоупа до реализации соответствующих сервисов и веб-слоя). Тестовая среда проверена "
        "(42/42 автотестов pytest при 91% покрытия кода, Smoke-прогон --demo без сбоев) и готова к проведению "
        "ручного тестирования на девятом дне практики.",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-8-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет Дня 8 сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День8_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day8_report()
