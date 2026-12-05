"""
Генератор официального отчета по практике: День 9.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Проведение ручного тестирования программного проекта».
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
        r_t.font.name = 'Times New Roman'
        r_t.font.size = Pt(11.5)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(15, 23, 42)
    r_b = p.add_run(text)
    r_b.font.name = 'Times New Roman'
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
                if "Passed" in val:
                    r.font.color.rgb = RGBColor(16, 125, 85)
                elif "Failed" in val or "Major" in val or "High" in val:
                    r.font.color.rgb = RGBColor(185, 28, 28)

    for row in table.rows:
        for idx, width_val in enumerate(col_widths_in):
            row.cells[idx].width = Inches(width_val)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def clean_md(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    return text.replace("`", "").strip()


def parse_bug_reports():
    """Читает подробные баг-репорты BUG-005..BUG-009 из docs/testing/BUG_REPORTS.md (SSOT)."""
    path = os.path.join(BASE_DIR, "docs", "testing", "BUG_REPORTS.md")
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    pos = content.find("## Подробные баг-репорты")
    body = content[pos:] if pos != -1 else content
    parts = re.split(r"\n### (BUG-\d+\..+?)\n", body)
    bugs = []
    for i in range(1, len(parts), 2):
        title = clean_md(parts[i])
        next_sec = parts[i + 1].split("\n### ")[0]
        raw_lines = [ln for ln in next_sec.splitlines() if ln.strip() and not ln.strip().startswith("---")]
        bugs.append((title, "\n".join(clean_md(ln) for ln in raw_lines)))
    return bugs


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
        "День 9. Проведение ручного тестирования программного проекта\n\n"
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


def build_day9_report():
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.79)
        section.bottom_margin = Inches(0.79)
        section.left_margin = Inches(1.18)
        section.right_margin = Inches(0.59)

    print("[*] Формирование титульного листа Дня 9...")
    build_title_page(doc)

    # 1. Цель и задачи работы
    add_header(doc, "1. Цель и задачи работы", level=1)
    add_body_p(
        doc,
        "Проведение функционального и нефункционального ручного тестирования проекта «TaskPulse», "
        "выполнение тест-кейсов Дня 8, фиксация фактических результатов, оформление баг-репортов, "
        "классификация и исправление приоритетных дефектов с повторным тестированием.",
        bold_prefix="Тема дня: ",
    )
    add_body_p(
        doc,
        "Проверить работоспособность разработанного приложения в реальных сценариях и на негативных "
        "входных данных, честно сравнить ожидаемое и фактическое поведение, оформить баг-репорты по "
        "обнаруженным отклонениям, устранить наиболее значимые ошибки в отдельной ветке fix/manual-testing "
        "и подтвердить исправления повторным и регрессионным тестированием.",
        bold_prefix="Цель работы: ",
    )

    # 2. Описание тестовой среды (Задание 1)
    add_header(doc, "2. Подготовка и описание тестовой среды", level=1)
    env_headers = ["Параметр стенда", "Фактическая конфигурация на Дне 9"]
    env_rows = [
        ("Операционная система", "Microsoft Windows 11 Pro (версия 10.0.26100 Build 26100)"),
        ("Версии инструментов", "Python 3.12.10, pytest 9.2.0, pytest-cov 7.1.0, Git"),
        ("Версия и коммит сборки", "TaskPulse v1.0.0, базовая ветка main (коммит bde1b9c) -> ветка фиксов fix/manual-testing"),
        ("Способ запуска приложения", "CLI: python -m src.main --interactive / --demo; Python Core API (TaskPulseApp) для API-функций"),
        ("Ресурсы и хранилище", "Хранение оперативное в памяти (in-memory; PostgreSQL на данном этапе не подключён), журнал application.log"),
        ("Тестовые данные", "Авто-админ CLI: admin / admin12345; тестовые аккаунты elena_dev, obs_user, dev_ttl, lead1, dev1; граничные числа и строки"),
    ]
    render_styled_table(doc, env_headers, env_rows, [2.0, 4.6])

    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "01_app_running_demo.png"),
        "Рисунок 1 — Подтверждение работоспособности приложения перед началом ручного тестирования (--demo)",
        width_in=5.8,
    )

    # 3. Перечень выполненных тест-кейсов (Задание 2)
    add_header(doc, "3. Перечень выполненных тест-кейсов (TC-01 – TC-20)", level=1)
    add_body_p(
        doc,
        "На основании комплекта TEST_CASES.md (День 8) вручную и полуавтоматически через реальные запуски CLI и Python API "
        "выполнены все 20 запланированных тест-кейсов (при минимальном пороге задания в 15). Результаты приведены в таблице.",
    )
    tc_headers = ["ID", "Дата", "Исполнитель", "Ожидаемый результат", "Фактический результат", "Статус", "Комментарий"]
    tc_rows = [
        ("TC-01", "02.12.2026", "Коновалов П.С.", "5 сценариев --demo ПРОЙДЕН, код 0", "Все 5 сценариев ПРОЙДЕН, completion_rate=25.8%, rc=0", "Passed", "Smoke стабилен"),
        ("TC-02", "02.12.2026", "Коновалов П.С.", "[+] Выполнен вход: admin", "Выведено [+] Выполнен вход: admin, меню работает", "Passed", "Пункт 6.Вход"),
        ("TC-03", "02.12.2026", "Коновалов П.С.", "AUTHENTICATION_ERROR и VALIDATION_ERROR без сбоя", "3 отказа обработаны штатно, CLI остался в сеансе", "Passed", "Надёжность входа"),
        ("TC-04", "02.12.2026", "Коновалов П.С.", "Нормализация, ConflictError на дублях, отказ email", "elena_dev создан; дубли -> ConflictError; bad -> ValidationError", "Passed", "Python API"),
        ("TC-05", "02.12.2026", "Коновалов П.С.", "Отказы OBSERVER и сброс при TTL=0", "3 PermissionDeniedError + сброс при expiry_minutes=0", "Passed", "RBAC + TTL"),
        ("TC-06", "02.12.2026", "Коновалов П.С.", "Создан [TP-101], в BACKLOG (1)", "[+] Задача создана: [TP-101], отображена в BACKLOG (1)", "Passed", "—"),
        ("TC-07", "02.12.2026", "Коновалов П.С.", "3 VALIDATION_ERROR (пустая, пробелы, АБ)", "Все 3 варианта отклонены VALIDATION_ERROR, доска пуста", "Passed", "—"),
        ("TC-08", "02.12.2026", "Коновалов П.С.", "0.01/1000.01/текст -> отказ; 0.02 -> успех", "Валидация точна; на доске вывелось (0.0166667ч)", "Passed", "Замечание BUG-009"),
        ("TC-09", "02.12.2026", "Коновалов П.С.", "tp-101 до DONE и Reopen в IN_PROGRESS", "Все 5 переходов успешны, на доске IN_PROGRESS (1)", "Passed", "—"),
        ("TC-10", "02.12.2026", "Коновалов П.С.", "Скачок/код 9/TP-999 отклонены", "INVALID_STATUS_TRANSITION, Некорректный номер, NOT_FOUND", "Passed", "—"),
        ("TC-11", "02.12.2026", "Коновалов П.С.", "3 в IN_PROGRESS, 4-я -> WIP_LIMIT_EXCEEDED", "TP-104 отклонена WIP-лимитом, осталась в TODO (1)", "Passed", "—"),
        ("TC-12", "02.12.2026", "Коновалов П.С.", "CODE_REVIEW макс 2; отказ set_wip для DEV", "TP-103 -> WIP_LIMIT_EXCEEDED; DEV -> PermissionDeniedError", "Passed", "—"),
        ("TC-13", "02.12.2026", "Коновалов П.С.", "usr_dev1 назначен, usr_ghost -> NotFoundError", "assigned=usr_dev1; призрак -> NotFoundError", "Passed", "Python API"),
        ("TC-14", "02.12.2026", "Коновалов П.С.", "spent=1.5/4.5ч, remaining=2.5/0.0ч", "Точный пересчёт без ухода остатка в минус", "Passed", "—"),
        ("TC-15", "02.12.2026", "Коновалов П.С.", "0/-15/1441 -> отказ; 1/1440 -> успех", "Все 6 граничных и текстовых проверок совпали 1-в-1", "Passed", "—"),
        ("TC-16", "02.12.2026", "Коновалов П.С.", "Запрет списания в DONE (STATE_CONFLICT)", "[ОШИБКА STATE_CONFLICT], spent_hours не вырос (0.0)", "Passed", "—"),
        ("TC-17", "02.12.2026", "Коновалов П.С.", "completion_rate=40.0%, effort_rate=90.0%", "planned=10.0, spent=9.0, completion=40.0, effort=90.0", "Passed", "—"),
        ("TC-18", "02.12.2026", "Коновалов П.С.", "Точная фильтрация по статусу/приоритету/тексту", "CRITICAL=[TP-101,103], TODO+usr_1=[TP-101], 'jwt'=[TP-101]", "Passed", "Python API"),
        ("TC-19", "02.12.2026", "Коновалов П.С.", "Пароли/токены скрыты (***REDACTED***)", "Секреты не попали в лог, фильтр сработал (2 замены)", "Passed", "Аудит лога"),
        ("TC-20", "02.12.2026", "Коновалов П.С.", "'99'/'help' -> предупреждение; '0' -> rc=0", "Команды отклонены без сбоя, '0' вышел с кодом 0", "Passed", "—"),
    ]
    render_styled_table(doc, tc_headers, tc_rows, [0.5, 0.72, 0.85, 1.4, 1.55, 0.65, 0.93], highlight_col=5)

    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "02_tc_manual_execution.png"),
        "Рисунок 2 — Реальный протокол выполнения ручных тест-кейсов (TC-06, TC-11, TC-16)",
        width_in=6.2,
    )

    # 4. Результаты негативного тестирования (Задание 3)
    add_header(doc, "4. Результаты дополнительного негативного тестирования", level=1)
    add_body_p(
        doc,
        "Дополнительно к основному прогону выполнены 10 целевых негативных и исследовательских проверок (при минимуме 8), "
        "позволивших вскрыть реальные граничные и пользовательские дефекты программы.",
    )
    neg_headers = ["ID", "Исходные условия", "Действия пользователя", "Ожидаемое поведение", "Фактическое поведение (до фиксов)", "Итог"]
    neg_rows = [
        ("NEG-01", "CLI (2.Создать)", "Ввод оценки с запятой: \"2,5\"", "Нормализация в 2.5 и создание задачи", "ValueError -> [ОШИБКА ВВОДА] (BUG-006)", "Failed"),
        ("NEG-02", "CLI (2.Создать)", "Ввод \"nan\" и \"inf\" в оценку", "VALIDATION_ERROR (конечное число)", "Оба отклонены VALIDATION_ERROR", "Passed"),
        ("NEG-03", "CLI (2.Создать)", "Название 205 и описание 2005 симв.", "Отказ по лимитам 200 и 2000", "Отказ с указанием границ длины", "Passed"),
        ("NEG-04", "CLI (4.Время), TP-101", "Минуты \"15.5\" и коммент 510 симв.", "Отказ формата и длины (> 500)", "Оба сработали корректно", "Passed"),
        ("NEG-05", "CLI, TP-101 в BACKLOG", "Перевод TP-101 снова в 1.BACKLOG", "Уведомление, что статус тот же", "Ложный вывод 'обновлен: BACKLOG' (BUG-007)", "Failed"),
        ("NEG-06", "CLI, поток без '0'", "Закрытие stdin (EOF / Ctrl+C)", "Мягкий выход через shutdown(), rc=0", "Traceback EOFError, CRITICAL лог, rc=1 (BUG-005)", "Failed"),
        ("NEG-07", "Python register_user", "Адреса \"user..test@mail.ru\", \"-bad@mail.ru\"", "Отклонение ValidationError", "Оба приняты regex (BUG-008)", "Failed"),
        ("NEG-08", "logger.py", "Указан каталог вместо файла лога", "Контролируемый StorageError", "StorageError [STORAGE_ERROR] поймано", "Passed"),
        ("NEG-09", "App после logout / cfg", "Операция после logout; wip_default=0", "Отказ после logout; 0 для обеих колонок", "logout ок; CODE_REVIEW получил 1 (BUG-009)", "Failed"),
        ("NEG-10", "CLI 3.Статус и 6.Вход", "Ключ \"  tp-101  \"; логин \"ADMIN\"", "Ключ найден; \"ADMIN\" отклонён", "Работает точно по спецификации", "Passed"),
    ]
    render_styled_table(doc, neg_headers, neg_rows, [0.6, 1.0, 1.35, 1.25, 1.75, 0.65], highlight_col=5)

    # 5. Обнаруженные дефекты и классификация (Задания 4–5)
    add_header(doc, "5. Обнаруженные дефекты и их классификация", level=1)
    add_body_p(
        doc,
        "По итогам проверок зафиксированы 5 реальных дефектов (нумерация продолжена с BUG-005 после BUG-001..BUG-004 Дня 6) "
        "без выдуманных ошибок, а также 1 качественное замечание Q-01 по охвату интерактивного меню CLI. "
        "Дефекты распределены по серьёзности (Severity) и приоритету (Priority) с учётом влияния на надёжность и данные.",
    )
    cls_headers = ["ID", "Дефект", "Severity", "Priority", "Обоснование классификации и решение"]
    cls_rows = [
        ("BUG-005", "Падение CLI (EOFError / Ctrl+C -> exit code 1 + traceback)", "Major", "High", "Нарушает корректность выхода и засоряет лог CRITICAL-сбоем при любом разрыве ввода. Исправлен первым."),
        ("BUG-006", "Отклонение дробной оценки с запятой (\"2,5\")", "Minor", "Medium", "Есть обход через точку, но мешает пользователям РФ-раскладки. Исправлен."),
        ("BUG-007", "Ложное 'обновлен: BACKLOG' при переводе в текущий статус", "Minor", "Medium", "Данные не портит, но вводит пользователя в заблуждение в CLI. Исправлен."),
        ("BUG-008", "Regex email пропускает '..' и ведущий '-' (-bad@mail.ru)", "Minor", "Medium", "Нарушает чистоту контактных данных регистрации. Исправлен с защитой от ReDoS."),
        ("BUG-009", "Вывод (0.0166667ч) на доске и CODE_REVIEW=1 при wip=0", "Trivial", "Low", "Чисто косметическое отображение и крайний случай конфига 0. Перенесён в бэклог Дня 10."),
    ]
    render_styled_table(doc, cls_headers, cls_rows, [0.65, 2.1, 0.75, 0.75, 2.35], highlight_col=2)

    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "03_bugs_found_before_fix.png"),
        "Рисунок 3 — Реальное воспроизведение обнаруженных ошибок (BUG-005..BUG-009) до исправлений",
        width_in=6.2,
    )

    # 6. Подробные баг-репорты (Задание 4)
    add_header(doc, "6. Подробные баг-репорты (BUG_REPORTS.md)", level=1)
    for bug_title, bug_body in parse_bug_reports():
        add_callout(doc, bug_body, title=bug_title)

    # 7. Процесс исправления ошибок (Задание 6)
    add_header(doc, "7. Процесс исправления ошибок в ветке fix/manual-testing", level=1)
    add_body_p(
        doc,
        "Для устранения четырёх приоритетных дефектов (BUG-005..BUG-008) была создана отдельная ветка Git "
        "fix/manual-testing. По каждому багу проанализирована причина в коде: добавлен перехват (EOFError, KeyboardInterrupt) "
        "в _execute_cli_action, run_interactive_cli и main() (src/main.py); добавлена замена ',' на '.' при чтении часов "
        "в _cli_create_ticket; реализовано сравнение статуса до и после вызова app.move_ticket (без обхода RBAC) в "
        "_cli_move_ticket; усилен валидатор validate_email_address в src/domain/validators.py с линейным по времени O(n) "
        "контролем двойных точек и граничных дефисов. Также добавлены 4 регрессионных автотеста в tests/test_manual_fixes_day9.py.",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "04_bug_fixes_diff.png"),
        "Рисунок 4 — Реальный diff исправлений BUG-005..BUG-008 в ветке fix/manual-testing (src/)",
        width_in=6.0,
    )

    # 8. Повторное и регрессионное тестирование (Задание 7)
    add_header(doc, "8. Результаты повторного и регрессионного тестирования", level=1)
    retest_headers = ["ID дефекта", "Исправление", "Повторная проверка", "Результат"]
    retest_rows = [
        ("BUG-005", "Перехват EOFError/KeyboardInterrupt в src/main.py, штатный shutdown(), code 0", "NEG-06 + TC-20 + test_bug_005", "Passed"),
        ("BUG-006", "Нормализация '.replace(\",\", \".\")' в _cli_create_ticket (src/main.py)", "NEG-01 + TC-08 + test_bug_006", "Passed"),
        ("BUG-007", "Сверка prev_status и сообщение [i] уже находится в статусе в _cli_move_ticket", "NEG-05 + TC-09 + test_bug_007", "Passed"),
        ("BUG-008", "Запрет '..', граничных '.'/'-' и O(n) проверка меток в validate_email_address", "NEG-07 + TC-04 + test_bug_008", "Passed"),
    ]
    render_styled_table(doc, retest_headers, retest_rows, [0.85, 3.05, 1.8, 0.9], highlight_col=3)

    add_body_p(
        doc,
        "Итоговая статистика Дня 9 (документирована в TEST_EXECUTION_REPORT.md): выполнено 30 ручных и "
        "негативных проверок (20 TC + 10 NEG), первоначально выявлено 5 реальных дефектов (5 Failed в NEG-пробах при 20/20 Passed в TC), "
        "4 приоритетных дефекта исправлены и повторно пройдены (Passed), 1 тривиальное замечание (BUG-009, Low) "
        "перенесено в бэклог. Регрессионный прогон полного комплекта pytest после всех правок: 46 passed за 7.15 с, покрытие кода 90%.",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "testing", "screenshots", "05_retest_and_pytest_passed.png"),
        "Рисунок 5 — Успешное повторное тестирование исправленных дефектов и регрессионный прогон 46 автотестов",
        width_in=6.2,
    )

    # 9. Ответы на контрольные вопросы (10 вопросов Дня 9)
    add_header(doc, "9. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Чем фактический результат отличается от ожидаемого?",
            "Ожидаемый результат формулируется заранее в тест-кейсе на основе спецификации («что система должна сделать»). "
            "Фактический результат — это реальный отклик и поведение программы, зафиксированные при запуске теста («что произошло на самом деле»).",
        ),
        (
            "2. Что означает статус Failed?",
            "Статус Failed присваивается проверке, если фактический результат расходится с ожидаемым: программа "
            "выдала неверный ответ, упала с ошибкой, пропустила некорректные данные или нарушила бизнес-правило.",
        ),
        (
            "3. Чем Severity отличается от Priority?",
            "Severity (серьёзность) характеризует техническую тяжесть влияния дефекта на работу системы (Critical, Major, Minor, Trivial). "
            "Priority (приоритет) определяет бизнес-очерёдность и срочность исправления (High, Medium, Low). Например, опечатка на логотипе может иметь "
            "низкую Severity (Trivial), но высокий Priority (High) перед релизом.",
        ),
        (
            "4. Какие дефекты считаются критическими?",
            "Дефекты класса Critical полностью блокируют работу ключевых функций системы, вызывают аварийное падение приложения без восстановления, "
            "приводят к потере/искажению данных или открывают уязвимости безопасности (утечку секретов, обход RBAC).",
        ),
        (
            "5. Для чего нужны шаги воспроизведения ошибки?",
            "Точные пошаговые действия позволяют другому разработчику стабильно повторить сбой в своей среде, локализовать точную причину в коде "
            "и объективно подтвердить устранение бага при повторном тестировании.",
        ),
        (
            "6. Что такое регрессионное тестирование?",
            "Повторное тестирование ранее работавших модулей и связанных функций после исправления ошибок или доработок, "
            "проводимое для гарантии того, что патч не сломал соседний функционал.",
        ),
        (
            "7. Почему после исправления ошибки необходимо повторно выполнять тест-кейс?",
            "Только повторный прогон тем же сценарием с тем же набором входных данных (Confirmation Testing / Retest) "
            "доказывает, что баг действительно устранен, а не замаскирован.",
        ),
        (
            "8. Можно ли считать приложение полностью протестированным после успешного выполнения 15 тестов?",
            "Нет. Исчерпывающее тестирование невозможно, 15 кейсов проверяют только базовый выбранный срез функций — помимо них "
            "остаются краевые негативные комбинации (как показали проверки NEG-01..NEG-10, вскрывшие 5 дефектов при 20/20 Passed в TC), "
            "нагрузка и ещё нереализованные модули (Web UI, БД).",
        ),
        (
            "9. Почему нельзя придумывать баг-репорты ради выполнения количественного требования?",
            "Фиктивные баги искажают реальную статистику качества продукта, вводят команду в заблуждение, тратят время разработчиков "
            "на поиск несуществующих проблем и нарушают профессиональную этику тестирования.",
        ),
        (
            "10. Какие доказательства необходимо приложить к баг-репорту?",
            "К баг-репорту прикладываются скриншоты интерфейса/терминала, полный текст или код сообщения об ошибке, трассировка стека (traceback), "
            "фрагменты файла журнала событий (application.log), а также использованные тестовые данные и параметры окружения.",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 10. Итоговые выводы
    add_header(doc, "10. Итоговые выводы", level=1)
    add_body_p(
        doc,
        "В ходе девятого дня производственной практики выполнено полноценное ручное и негативное тестирование системы «TaskPulse v1.0.0» "
        "(20 плановых тест-кейсов TC-01..TC-20 и 10 негативных проверок NEG-01..NEG-10). При плановом прогоне подтверждена работоспособность "
        "основных бизнес-потоков (20 Passed), а при расширенных негативных пробах обнаружены 5 реальных дефектов (BUG-005..BUG-009).",
    )
    add_body_p(
        doc,
        "Четыре приоритетных дефекта (BUG-005, BUG-006, BUG-007, BUG-008) исправлены в изолированной ветке fix/manual-testing, "
        "покрыты новыми автотестами в tests/test_manual_fixes_day9.py и подтверждены повторным тестированием вместе с общим регрессионным "
        "прогоном pytest (46/46 Passed, покрытие кода 90%). Результаты зафиксированы в docs/testing/ (TEST_EXECUTION_REPORT.md, "
        "BUG_REPORTS.md, screenshots/) и объединены с веткой main.",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-9-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет Дня 9 сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День9_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day9_report()
