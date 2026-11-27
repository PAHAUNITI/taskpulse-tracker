"""
Генератор официального отчета по практике: День 5.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Система контроля и распределения задач для командной разработки (Lightweight Issue Tracker / Kanban) — TaskPulse».
"""

import os
import shutil
import ctypes
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)


def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="D3D3D3"):
    tblPr = table._tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    for border_name in ['top', 'left', 'bottom', 'right', 'insideH']:
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), color)
        tblBorders.append(border)
    v_border = OxmlElement('w:insideV')
    v_border.set(qn('w:val'), 'single')
    v_border.set(qn('w:sz'), '4')
    v_border.set(qn('w:space'), '0')
    v_border.set(qn('w:color'), color)
    tblBorders.append(v_border)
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
        run.font.size = Pt(16)
        run.font.color.rgb = RGBColor(15, 23, 42)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    elif level == 2:
        run.font.size = Pt(14)
        run.font.color.rgb = RGBColor(30, 41, 59)
    else:
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(51, 65, 85)
    return p


def add_body_p(doc, text, bold_prefix="", indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(4)
    if indent:
        p.paragraph_format.first_line_indent = Inches(0.49)
    else:
        p.paragraph_format.first_line_indent = Inches(0)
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
    set_table_borders(tbl, color="CBD5E1")
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, "F1F5F9")
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(2)
    if title:
        r_t = p.add_run(f"📌 {title}\n")
        r_t.font.name = 'Times New Roman'
        r_t.font.size = Pt(11.5)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(30, 41, 59)
    r_b = p.add_run(text)
    r_b.font.name = 'Times New Roman'
    r_b.font.size = Pt(11)
    r_b.font.color.rgb = RGBColor(51, 65, 85)
    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_after = Pt(4)


def add_code_box(doc, code_str, caption):
    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    r_cap = p_cap.add_run(caption)
    r_cap.font.name = 'Times New Roman'
    r_cap.font.size = Pt(10.5)
    r_cap.italic = True

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="94A3B8")
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, "0F172A")
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.space_after = Pt(0)
    r_c = p.add_run(code_str.strip())
    r_c.font.name = 'Consolas'
    r_c.font.size = Pt(9.5)
    r_c.font.color.rgb = RGBColor(226, 232, 240)

    p_post = doc.add_paragraph()
    p_post.paragraph_format.space_after = Pt(4)


def add_image_box(doc, img_path, caption, width_in=6.2):
    if not os.path.exists(img_path):
        print(f"[!] Предупреждение: изображение не найдено {img_path}")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(10)
    p_img.paragraph_format.space_after = Pt(4)
    run_img = p_img.add_run()
    run_img.add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r_cap = p_cap.add_run(caption)
    r_cap.font.name = 'Times New Roman'
    r_cap.font.size = Pt(10.5)
    r_cap.italic = True


def build_title_page(doc):
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_top = p_top.add_run(
        "ДЕПАРТАМЕНТ ОБРАЗОВАНИЯ И НАУКИ ГОРОДА МОСКВЫ\n"
        "ГБПОУ «КОЛЛЕДЖ СВЯЗИ № 54» ИМЕНИ П.М. ВОСТРУХИНА\n"
        "Отделение информационных технологий и телекоммуникаций"
    )
    r_top.font.name = 'Times New Roman'
    r_top.font.size = Pt(11)
    r_top.bold = True

    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(80)

    p_main = doc.add_paragraph()
    p_main.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_main = p_main.add_run("ОТЧЕТ ПО ПРОИЗВОДСТВЕННОЙ ПРАКТИКЕ\nДЕНЬ 5")
    r_main.font.name = 'Times New Roman'
    r_main.font.size = Pt(20)
    r_main.bold = True
    r_main.font.color.rgb = RGBColor(15, 23, 42)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(12)
    p_sub.paragraph_format.space_after = Pt(100)
    r_sub = p_sub.add_run(
        "Тема: «Завершение разработки программных модулей и интеграция в единое приложение»\n"
        "Проект: «Система контроля и распределения задач для командной разработки (TaskPulse)»"
    )
    r_sub.font.name = 'Times New Roman'
    r_sub.font.size = Pt(13)
    r_sub.font.color.rgb = RGBColor(51, 65, 85)

    p_info = doc.add_paragraph()
    p_info.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_info.paragraph_format.line_spacing = 1.2
    p_info.paragraph_format.space_after = Pt(80)
    r_info = p_info.add_run(
        "Выполнил: студент группы ИСП 431\n"
        "Специальность: 09.02.07\n"
        "«Информационные системы и программирование»\n"
        "Коновалов П.С.\n\n"
        "Проверил: преподаватель\n"
        "Роман Владимирович\n"
        "Оценка: ___________________"
    )
    r_info.font.name = 'Times New Roman'
    r_info.font.size = Pt(12)

    p_bot = doc.add_paragraph()
    p_bot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_bot = p_bot.add_run("Москва, 2026 г.")
    r_bot.font.name = 'Times New Roman'
    r_bot.font.size = Pt(12)

    doc.add_page_break()


def build_day5_report():
    doc = docx.Document()

    # Поля страницы по ГОСТ
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.79)     # 2 см
        section.bottom_margin = Inches(0.79)  # 2 см
        section.left_margin = Inches(1.18)    # 3 см
        section.right_margin = Inches(0.59)   # 1.5 см

    print("[*] Формирование титульного листа...")
    build_title_page(doc)

    print("[*] Формирование основного содержания отчета Дня 5...")

    # Раздел 1. Введение и цели работы
    add_header(doc, "1. Введение и цель работы", level=1)
    add_body_p(doc, 
        "В рамках пятого дня производственной практики осуществляется ключевой этап жизненного цикла разработки "
        "программного обеспечения — финальная доработка программных компонентов, устранение функциональных дефицитов, "
        "построение централизованного фасада приложения (Application Orchestrator / DI Container), реализация единой "
        "точки запуска (Single Entry Point) и проведение комплексного интеграционного тестирования сквозных пользовательских "
        "сценариев. В качестве объекта разработки выступает программный комплекс «TaskPulse» — легковесный трекер задач и "
        "инструмент канбан-управления для гибких IT-команд.",
        bold_prefix="Цель практической работы: "
    )
    add_body_p(doc,
        "1. Провести детальный аудит состояния модулей Auth, Tasks и TimeTracking, разработанных в День 4;\n"
        "2. Устранить функциональные разрывы (добавить поиск/фильтрацию тикетов и расчет Burndown метрик спринта);\n"
        "3. Реализовать фасад TaskPulseApp (src/app.py) с внедрением зависимостей и сессионным контекстом безопасности;\n"
        "4. Разработать главную точку входа (src/main.py) с поддержкой автоматической E2E демонстрации и интерактивного CLI;\n"
        "5. Выполнить сквозную интеграцию не менее трех компонентов системы с передачей типизированных данных;\n"
        "6. Провести первичное тестирование не менее пяти ключевых сквозных сценариев и составить матрицу соответствия архитектуре;\n"
        "7. Обеспечить покрытие автоматизированными тестами свыше 80% по стандарту TDD (Everything Claude Code);\n"
        "8. Зафиксировать изменения в Git-репозитории с оформлением коммита по спецификации Conventional Commits.",
        bold_prefix="Основные задачи дня:\n",
        indent=False
    )

    # Раздел 2. Анализ текущего состояния проекта и аудит модулей
    add_header(doc, "2. Анализ текущего состояния проекта и аудит модулей", level=1)
    add_body_p(doc,
        "На этапе завершения четвертого дня практики в проекте была сформирована базовая трехслойная архитектура, включающая "
        "чистые доменные контракты (src/domain/contracts.py), иерархию типизированных исключений (src/domain/exceptions.py) "
        "и три изолированных модуля. Однако компоненты функционировали автономно и требовали связывания в единый рабочий "
        "контур, согласования сессионного контекста и расширения аналитической функциональности. Ниже приведена матрица "
        "аудита программных компонентов, зафиксированная на начало Дня 5."
    )

    # Таблица аудита компонентов
    tbl_audit = doc.add_table(rows=4, cols=4)
    tbl_audit.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_audit, color="94A3B8")

    headers_audit = ["Компонент (Модуль)", "Реализованная функциональность", "Необходимые доработки", "Статус готовности"]
    for i, h in enumerate(headers_audit):
        cell = tbl_audit.rows[0].cells[i]
        set_cell_background(cell, "1E293B")
        set_cell_margins(cell, 100, 100, 120, 120)
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10.5)
        r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)

    audit_data = [
        ("Auth Module\n(src/modules/auth)",
         "Хэширование PBKDF2-HMAC-SHA256 (100k), генерация соли, валидация RFC-email, выдача криптографического токена AuthSession, RBAC-роли.",
         "Добавление срока жизни токенов (expires_at), методы get_user() и get_user_by_username() для извлечения профиля по ID.",
         "95% (Доработан)"),
        ("Tasks Module\n(src/modules/tasks)",
         "Жизненный цикл задач (BACKLOG->TODO->IN_PROGRESS->CODE_REVIEW->DONE), валидация длины и оценки, контроль WIP-лимитов.",
         "Реализация метода filter_tasks() для фильтрации по статусу/приоритету/исполнителю, и метода get_board() для раскладки Канбан-доски.",
         "92% (Доработан)"),
        ("Time Tracking Module\n(src/modules/time_tracking)",
         "Списание времени по задачам, пересчет spent_minutes и remaining_minutes, вычисление прогресса выполнения в процентах.",
         "Реализация модуля аналитики calculate_sprint_burndown() для оценки остаточной трудоемкости спринта и закрытия скоупа.",
         "90% (Доработан)"),
    ]

    for row_idx, data in enumerate(audit_data, start=1):
        for col_idx, text in enumerate(data):
            cell = tbl_audit.rows[row_idx].cells[col_idx]
            if row_idx % 2 == 1:
                set_cell_background(cell, "F8FAFC")
            else:
                set_cell_background(cell, "FFFFFF")
            set_cell_margins(cell, 90, 90, 110, 110)
            p = cell.paragraphs[0]
            r = p.add_run(text)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(10)
            if col_idx == 3:
                r.bold = True
                r.font.color.rgb = RGBColor(16, 185, 129)

    add_body_p(doc,
        "По результатам аудита было принято архитектурное решение не перегружать отдельные сервисы перекрестными вызовами "
        "напрямую (во избежание циклических зависимостей Circular Dependency), а применить классический паттерн проектирования "
        "«Фасад» (Facade) в сочетании с внедрением зависимостей (Dependency Injection).",
        indent=True
    )

    # Раздел 3. Перечень завершенных программных модулей
    add_header(doc, "3. Перечень завершенных программных модулей", level=1)
    add_body_p(doc,
        "В соответствии с этапом 2 технического задания функциональность всех компонентов была расширена и подготовлена "
        "к бесшовной интеграции. Ниже приведено описание каждого завершенного модуля системы:"
    )

    add_body_p(doc,
        "Отвечает за регистрацию, хранение учетных записей, проверку аутентификационных данных и управление жизненным "
        "циклом сессий. В модуль интегрировано криптографическое хэширование паролей с уникальной солью (16 байт) и "
        "безопасная сверка хэшей через функцию secrets.compare_digest(), исключающая уязвимости типа Timing Attack. Модуль "
        "генерирует криптографически стойкие 24-байтные токены и проверяет права пользователей на основе ролевой модели (RBAC).",
        bold_prefix="1. Модуль аутентификации и безопасности (src/modules/auth): "
    )
    add_body_p(doc,
        "Реализует доменную логику канбан-управления разработкой. Обеспечивает генерацию задач в бэклоге с уникальными ключами "
        "вида TP-101, контроль матрицы допустимых переходов статусов (VALID_STATUS_TRANSITIONS), валидацию входных данных "
        "(название от 3 до 120 символов, неотрицательная трудоемкость) и строгое соблюдение лимитов незавершенного производства "
        "(WIP Limits). Доработанный метод filter_tasks() обеспечивает поиск тикетов по атрибутам и текстовым запросам.",
        bold_prefix="2. Модуль управления задачами и Канбан-доски (src/modules/tasks): "
    )
    add_body_p(doc,
        "Обеспечивает точную фиксацию затраченного сотрудниками времени, привязку списаний к тикетам и автоматический "
        "пересчет метрик задачи (spent_minutes увеличивается, remaining_minutes уменьшается). Аналитический блок пополнился "
        "функцией calculate_sprint_burndown(), вычисляющей общую запланированную емкость, фактически отработанное время, остаток "
        "трудоемкости спринта и процент выполнения запланированного объема.",
        bold_prefix="3. Модуль учета трудозатрат и аналитики (src/modules/time_tracking): "
    )

    # Раздел 4. Описание точки входа приложения (Single Entry Point) и фасада
    add_header(doc, "4. Точка входа приложения (Single Entry Point) и фасад системы", level=1)
    add_body_p(doc,
        "Для устранения разрозненности запуска и организации единого централизованного управления был разработан фасад "
        "TaskPulseApp (src/app.py) и исполняемый файл main.py, реализующий концепцию единой точки входа (Single Entry Point). "
        "Фасад инкапсулирует сложность взаимодействия модулей, управляет контекстом сессии пользователя (current_user, "
        "current_session) и автоматически транслирует ролевые проверки в нижележащие сервисы.",
        bold_prefix="Архитектурное решение: "
    )
    add_body_p(doc,
        "Файл main.py поддерживает два взаимодополняющих режима функционирования:\n"
        "• Автоматический режим (по умолчанию или --demo): последовательно выполняет сквозной прогон всех пяти регламентированных "
        "пользовательских сценариев, валидирует отклики системы и выводит форматированный аналитический отчет спринта;\n"
        "• Интерактивный режим (--interactive): запускает консольное меню для оператора, позволяющее в интерактивном режиме "
        "создавать задачи, менять статусы, списывать время и просматривать доску в реальном времени.",
        indent=True
    )

    # Фрагменты кода
    add_header(doc, "5. Фрагменты исходного кода интеграции", level=1)
    add_body_p(doc,
        "Ниже приведены ключевые листинги программного кода, демонстрирующие реализацию паттерна Facade, механизм внедрения "
        "зависимостей и организацию единой точки запуска приложения."
    )

    code_app = (
        "class TaskPulseApp:\n"
        "    '''Фасад и оркестратор ядра системы TaskPulse.'''\n"
        "    def __init__(self, config=None, auth_service=None, task_service=None, time_service=None):\n"
        "        self.config = config or load_config()\n"
        "        self.auth_service = auth_service or AuthService()\n"
        "        self.task_service = task_service or TaskService()\n"
        "        self.time_service = time_service or TimeTrackingService(self.task_service)\n"
        "        self._current_user: Optional[User] = None\n"
        "        self._current_session: Optional[AuthSession] = None\n"
        "        self._configure_kanban_limits()\n\n"
        "    def login(self, username: str, password: str) -> AuthSession:\n"
        "        session = self.auth_service.authenticate(username, password)\n"
        "        user = self.auth_service.get_user(session.user_id)\n"
        "        self._current_session, self._current_user = session, user\n"
        "        return session\n\n"
        "    def create_ticket(self, project_id, title, description, priority, task_type, estimated_hours) -> Task:\n"
        "        user = self._require_auth()\n"
        "        return self.task_service.create_task(\n"
        "            project_id=project_id, title=title, description=description,\n"
        "            priority=priority, task_type=task_type, estimated_hours=estimated_hours,\n"
        "            creator_id=user.id, actor_role=user.role\n"
        "        )\n\n"
        "    def move_ticket(self, task_id: str, new_status: TaskStatus) -> Task:\n"
        "        user = self._require_auth()\n"
        "        return self.task_service.move_task_status(task_id, new_status, user.role)\n\n"
        "    def log_spent_time(self, task_id: str, duration_minutes: int, comment: str = '') -> Worklog:\n"
        "        user = self._require_auth()\n"
        "        return self.time_service.log_work(task_id, duration_minutes, user.id, comment, user.role)"
    )
    add_code_box(doc, code_app, "Листинг 1 — Реализация оркестратора и фасада приложения (src/app.py)")

    code_burndown = (
        "def calculate_sprint_burndown(tasks: List[Task], capacity_hours: float) -> Dict[str, Any]:\n"
        "    '''Рассчитывает аналитические метрики спринта и данные Burndown.'''\n"
        "    total_estimated_min = sum(t.estimated_minutes for t in tasks)\n"
        "    total_spent_min = sum(t.spent_minutes for t in tasks)\n"
        "    total_remaining_min = sum(t.remaining_minutes for t in tasks)\n"
        "    planned_hours = round(total_estimated_min / 60.0, 2)\n"
        "    spent_hours = round(total_spent_min / 60.0, 2)\n"
        "    remaining_hours = round(total_remaining_min / 60.0, 2)\n"
        "    completed_count = sum(1 for t in tasks if t.status == TaskStatus.DONE)\n"
        "    rate = round(min(100.0, (spent_hours / planned_hours) * 100.0), 1) if planned_hours > 0 else 0.0\n"
        "    return {\n"
        "        'planned_hours': planned_hours, 'spent_hours': spent_hours, 'remaining_hours': remaining_hours,\n"
        "        'capacity_hours': round(capacity_hours, 2), 'completed_tasks': completed_count,\n"
        "        'total_tasks': len(tasks), 'completion_rate': rate,\n"
        "    }"
    )
    add_code_box(doc, code_burndown, "Листинг 2 — Аналитический алгоритм расчета метрик спринта Burndown (src/modules/time_tracking/analytics.py)")

    # Раздел 6. Описание взаимодействия между модулями и архитектурная схема
    add_header(doc, "6. Архитектурная схема взаимодействия модулей", level=1)
    add_body_p(doc,
        "Взаимодействие компонентов в интегрированной системе построено на принципах слабой связанности (Loose Coupling) "
        "и высокой зацепленности (High Cohesion). Единая точка входа передает поток управления фасаду TaskPulseApp. Фасад "
        "обращается к AuthService для верификации прав, передает идентификаторы в TaskService для модификации состояния задач "
        "и координирует TimeTrackingService для регистрации списаний времени. Обмен информацией между модулями происходит "
        "исключительно через неизменяемые доменные контракты (DTO User, Task, Worklog, AuthSession).",
        indent=True
    )

    diagram_arch = os.path.join(os.path.dirname(__file__), "docs", "diagrams", "module_integration_architecture.png")
    add_image_box(doc, diagram_arch, "Рисунок 1 — Архитектурная схема интеграции модулей через фасад TaskPulseApp")

    # Раздел 7. Скриншот структуры проекта
    add_header(doc, "7. Физическая структура каталогов и файлов проекта", level=1)
    add_body_p(doc,
        "На момент завершения Дня 5 файловая структура программного комплекса строго упорядочена в соответствии со стандартами "
        "чистой модульной архитектуры. Выделены директории конфигурации (config), документации и отчетов (docs), исходного "
        "кода (src) и комплексных тестов (tests).",
        indent=True
    )

    diagram_tree = os.path.join(os.path.dirname(__file__), "docs", "diagrams", "project_tree_day5.png")
    add_image_box(doc, diagram_tree, "Рисунок 2 — Снимок структуры каталогов и файлов проекта на День 5 (tree /F)")

    # Раздел 8. Скриншоты работающего приложения
    add_header(doc, "8. Результаты запуска приложения через единую точку входа", level=1)
    add_body_p(doc,
        "При запуске файла main.py инициируется сквозная интеграционная сессия, в процессе которой последовательно проверяются "
        "все подсистемы: от инициализации параметров БД и WIP-лимитов до ролевой аутентификации, генерации задач, перемещения "
        "карточек по Kanban-доске и формирования финального отчета Burndown спринта. На Рисунке 3 представлен снимок реального "
        "консольного вывода приложения.",
        indent=True
    )

    diagram_console = os.path.join(os.path.dirname(__file__), "docs", "diagrams", "console_demo_screenshot.png")
    add_image_box(doc, diagram_console, "Рисунок 3 — Скриншот работы консольного интерфейса main.py (Сценарии 1–5)")

    # Раздел 9. Таблица результатов тестирования (5 сценариев)
    add_header(doc, "9. Первичное тестирование интеграции и матрица сценариев", level=1)
    add_body_p(doc,
        "В соответствии с техническим заданием проведена проверка пяти обязательных пользовательских сценариев. Все сценарии "
        "были протестированы как вручную через точку входа main.py, так и автоматически с помощью фреймворка pytest в рамках "
        "тестового набора tests/test_integration_day5.py. В таблице ниже зафиксированы результаты верификации."
    )

    tbl_tests = doc.add_table(rows=6, cols=4)
    tbl_tests.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_tests, color="94A3B8")

    headers_tests = ["Сценарий", "Ожидаемый результат", "Фактический результат", "Статус"]
    for i, h in enumerate(headers_tests):
        cell = tbl_tests.rows[0].cells[i]
        set_cell_background(cell, "1E293B")
        set_cell_margins(cell, 100, 100, 120, 120)
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10.5)
        r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)

    test_rows = [
        ("Сценарий 1.\nИнициализация приложения и DI-контейнера",
         "Корректная загрузка настроек из AppConfig (DB, JWT, WIP=3). Безошибочное создание экземпляров AuthService, TaskService и TimeTrackingService.",
         "Конфигурация успешно загружена в память. Сервисы связаны через DI без циклических ссылок. Инициализирован фасад TaskPulseApp.",
         "Пройден"),
        ("Сценарий 2.\nАутентификация и сессионный контекст RBAC",
         "Регистрация Тимлида и Разработчика с хэшированием паролей. Успешный вход по логину/паролю с выдачей AuthSession. Блокировка неверного пароля.",
         "Выданы сессионные токены с временем жизни expires_at. При неверном пароле выброшено AuthenticationError. Установлен current_user.",
         "Пройден"),
        ("Сценарий 3.\nСоздание тикетов в бэклоге с валидацией",
         "Автогенерация ключей TP-101..TP-103. Расчет estimated_minutes. Выброс ValidationError при пустом заголовке или отрицательной оценке.",
         "Задачи успешно сформированы в статусе BACKLOG. Валидация отклонила пустые заголовки и некорректную трудоемкость.",
         "Пройден"),
        ("Сценарий 4.\nДвижение по Kanban и контроль WIP-лимитов",
         "Перевод BACKLOG -> TODO -> IN_PROGRESS. Блокировка недопустимых скачков статуса. Блокировка четвертой задачи при лимите WIP = 3.",
         "Статусы обновлены без мутации исходных сущностей. При попытке перегрузки колонки IN_PROGRESS выброшено WipLimitExceededError.",
         "Пройден"),
        ("Сценарий 5.\nСписание времени и аналитика Burndown",
         "Регистрация списаний 150 мин и 90 мин. Автопересчет spent/remaining. Перевод в DONE. Корректный расчет процента закрытия спринта.",
         "Трудоемкость пересчитана: списано 4.0 ч, остаток 11.5 ч. Burndown аналитика показала процент выполнения скоупа 25.8%.",
         "Пройден"),
    ]

    for row_idx, data in enumerate(test_rows, start=1):
        for col_idx, text in enumerate(data):
            cell = tbl_tests.rows[row_idx].cells[col_idx]
            if row_idx % 2 == 1:
                set_cell_background(cell, "F8FAFC")
            else:
                set_cell_background(cell, "FFFFFF")
            set_cell_margins(cell, 90, 90, 110, 110)
            p = cell.paragraphs[0]
            r = p.add_run(text)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(10)
            if col_idx == 3:
                r.bold = True
                r.font.color.rgb = RGBColor(16, 185, 129)

    add_body_p(doc,
        "Для подтверждения математической надежности и исключения регрессий был запущен полный комплекс юнит- и интеграционных "
        "тестов (pytest). Результаты тестирования с отчетом о покрытии кода (pytest-cov) приведены на Рисунке 4.",
        indent=True
    )

    diagram_pytest = os.path.join(os.path.dirname(__file__), "docs", "diagrams", "pytest_coverage_screenshot.png")
    add_image_box(doc, diagram_pytest, "Рисунок 4 — Результаты прогона 25 тестов pytest и замер покрытия (81% суммарно, 100% фасад)")

    # Раздел 10. Проверка соответствия архитектуре (День 3 vs День 5)
    add_header(doc, "10. Проверка соответствия разработанной системы архитектуре", level=1)
    add_body_p(doc,
        "На этапе 6 практики было проведено детальное сопоставление созданной программной системы с архитектурными решениями "
        "и диаграммами, спроектированными в День 3. Результаты аудита соответствия представлены ниже:",
        indent=True
    )

    add_body_p(doc,
        "Реализованная компонентная структура (Auth, Tasks, TimeTracking, Facade, Config) полностью соответствует Component Diagram. "
        "Интерфейсы взаимодействия согласованы, модули взаимодействуют через строгие контракты данных.",
        bold_prefix="• Соответствие диаграмме компонентов (UML Component Diagram): "
    )
    add_body_p(doc,
        "Сущности User, Task, Worklog, Sprint и AuthSession реализованы как иммутабельные dataclass-объекты, в точности повторяющие "
        "поля, связи и типы данных, спроектированные на диаграмме классов в День 3.",
        bold_prefix="• Соответствие диаграмме классов (UML Class Diagram): "
    )
    add_body_p(doc,
        "Все 12 функциональных требований MVP (FR-01..FR-12), включая ролевую модель RBAC, жизненный цикл тикетов, контроль WIP-лимитов, "
        "списание трудозатрат и расчет Burndown метрик, полностью реализованы в кодовой базе и покрыты автотестами.",
        bold_prefix="• Реализация требований (FR-01 — FR-12): "
    )
    add_body_p(doc,
        "В ходе интеграции не возникло критических расхождений с первоначальным архитектурным проектом. Единственным позитивным "
        "уточнением стало введение дополнительного паттерна Facade (TaskPulseApp), который не отменяет спроектированные компоненты, "
        "а упрощает их оркестрацию и повышает устойчивость системы к сбоям.",
        bold_prefix="• Вывод по архитектурному соответствию: "
    )

    # Раздел 11. Ссылка на Git и коммиты
    add_header(doc, "11. Фиксация результатов разработки в репозитории Git", level=1)
    add_body_p(doc,
        "Все программные модули, интеграционный фасад, точка запуска main.py, тесты и документация зафиксированы в системе контроля "
        "версий Git в соответствии с методологией Conventional Commits. Проект размещен в открытом репозитории на платформе GitHub.",
        indent=True
    )
    add_callout(doc,
        "Ссылка на удаленный репозиторий проекта:\n"
        "https://github.com/pahauniti/taskpulse-tracker\n\n"
        "Основная ветка: main\n"
        "Текущий коммит Дня 5: feat: complete application module integration, entrypoint, and Day 5 report",
        title="Информация о репозитории GitHub"
    )

    # Раздел 12. Ответы на 10 контрольных вопросов
    add_header(doc, "12. Ответы на контрольные вопросы", level=1)

    questions_and_answers = [
        ("1. Что такое интеграция программных модулей и какие цели она преследует?",
         "Интеграция программных модулей — это этап процесса разработки программного обеспечения, на котором отдельные, ранее "
         "независимо разработанные и оттестированные программные компоненты (модули, библиотеки, сервисы) объединяются в единую "
         "согласованную систему. Основными целями интеграции являются: обеспечение корректного обмена данными между подсистемами, "
         "проверка совместимости интерфейсов (API, сигнатур методов), подтверждение выполнения сквозных функциональных требований "
         "системы и обнаружение дефектов взаимодействия (interface defects), которые невозможно выявить при изолированном модульном тестировании."),

        ("2. Какие существуют подходы к интеграции (снизу-вверх, сверху-вниз, «большой взрыв»)? В чём их преимущества и недостатки?",
         "Выделяют три классических подхода к интеграции:\n"
         "1) Снизу-вверх (Bottom-Up): первыми интегрируются низкоуровневые базовые модули (БД, доменные сущности, утилиты), а затем над "
         "ними надстраиваются высокоуровневые. Плюсы: раннее тестирование фундаментальной логики, не требуются драйверы-заглушки базы; "
         "минусы: пользовательский интерфейс и сквозные сценарии проверяются в самую последнюю очередь.\n"
         "2) Сверху-вниз (Top-Down): интеграция начинается с точки входа и пользовательского интерфейса, а нижние модули заменяются заглушками "
         "(stubs). Плюсы: ранняя демонстрация рабочего прототипа заказчику; минусы: сложность написания реалистичных заглушек для сложных сервисов.\n"
         "3) «Большой взрыв» (Big Bang): все модули собираются воедино одновременно на финальном этапе. Плюс: кажущаяся быстрота; "
         "минус: крайне сложная локализация ошибок, высокий риск критических рассинхронов интерфейсов и срыва сроков."),

        ("3. Что такое единая точка входа (Single Entry Point) в приложении? Зачем она нужна?",
         "Единая точка входа (Single Entry Point) — это централизованный архитектурный узел или исполняемый файл (например, main.py "
         "или index.js), через который инициируется запуск приложения, считывание параметров конфигурации окружения, инициализация "
         "пулов соединений с базами данных, регистрация маршрутов и запуск основного цикла событий (Event Loop / CLI). Единая точка "
         "входа предотвращает несанкционированный или фрагментарный запуск подсистем в неинициализированном состоянии, обеспечивает "
         "детерминированный порядок развертывания компонентов и централизует глобальную обработку критических ошибок."),

        ("4. Какие проблемы чаще всего возникают при интеграции независимых программных модулей?",
         "Наиболее распространенными интеграционными проблемами являются:\n"
         "• Несоответствие форматов и типов данных (например, передача времени в миллисекундах вместо ISO-строки или несовпадение enum-статусов);\n"
         "• Семантические разночтения интерфейсов (один модуль ожидает чистый вес задачи, а другой — суммарный с дочерними);\n"
         "• Циклические зависимости (Circular Dependencies) при взаимном импорте сервисов;\n"
         "• Несогласованность обработки исключений (один модуль ожидает None, а другой выбрасывает необработанное исключение);\n"
         "• Гонки данных и разделяемое изменяемое состояние (Shared Mutable State)."),

        ("5. Что такое сквозной сценарий (End-to-End сценарий) и чем он отличается от модульного тестирования?",
         "Сквозной (End-to-End, E2E) сценарий моделирует непрерывную цепочку действий реального пользователя от начала до логического "
         "завершения задачи, затрагивая всю систему целиком (от пользовательского интерфейса через бизнес-логику до базы данных). "
         "Отличие от модульного тестирования: юнит-тесты проверяют изолированную функцию или метод в полной изоляции с моками (тест "
         "хэширования пароля), тогда как E2E-тест проверяет весь путь: пользователь регистрируется -> авторизуется -> создает задачу -> "
         "двигает ее по колонкам доски -> списывает часы -> получает Burndown-отчет."),

        ("6. Как организуется передача данных между модулями, если они разработаны независимо?",
         "Для организации надежного обмена данными между независимыми компонентами применяются:\n"
         "1) Использование неизменяемых объектов передачи данных (DTO / Data Transfer Objects) и доменных контрактов (Domain Contracts), "
         "зафиксированных в общем разделяемом модуле (src/domain/contracts.py);\n"
         "2) Паттерн «Преобразователь / Адаптер» (Adapter), который транслирует внутреннее представление данных одного модуля в формат другого;\n"
         "3) Слабосвязанные каналы взаимодействия: шины событий (Event Bus), очереди сообщений (Message Queue) или унифицированные REST/RPC интерфейсы."),

        ("7. Что такое фасад (Facade) и как этот паттерн применяется при интеграции модулей?",
         "Фасад (Facade) — это структурный паттерн проектирования, предоставляющий простой и унифицированный высокоуровневый интерфейс "
         "к сложной подсистеме, состоящей из множества взаимосвязанных классов и модулей. При интеграции модулей фасад (в нашем проекте — "
         "TaskPulseApp) скрывает внутреннюю маршрутизацию вызовов между AuthService, TaskService и TimeTrackingService, избавляя клиентский код "
         "(main.py или будущий API-контроллер) от необходимости знать о внутренних зависимостях, правилах DI и порядке вызова вспомогательных методов."),

        ("8. Как обеспечить обработку ошибок при взаимодействии нескольких компонентов системы?",
         "Надежная обработка ошибок в многокомпонентной системе достигается следующими архитектурными практиками:\n"
         "• Проектирование единой иерархии типизированных доменных исключений, наследующихся от базового класса (DomainError -> "
         "AuthenticationError, ValidationError, WipLimitExceededError);\n"
         "• Принцип «Fail Fast»: входные аргументы валидируются немедленно на границе модуля до выполнения тяжелых операций;\n"
         "• Централизованные перехватчики (Global Exception Handlers / Middleware) на уровне фасада и точки входа, которые логируют "
         "технический стек вызовов и возвращают пользователю понятное структурированное сообщение об ошибке;\n"
         "• Транзакционность и откат состояния (Rollback) при сбое в середине цепочки вызовов."),

        ("9. Что такое регрессионное тестирование и почему оно важно после интеграции?",
         "Регрессионное тестирование — это повторное выполнение ранее созданных тестовых наборов с целью убедиться, что внесенные доработки, "
         "исправления ошибок или интеграционное связывание компонентов не нарушили работоспособность уже функционировавших модулей "
         "(не вызвали «регресс» системы). После интеграции регрессионное тестирование критически важно, поскольку объединение модулей "
         "часто непреднамеренно изменяет глобальные состояния, пути импорта или зависимости, что может вывести из строя базовые функции."),

        ("10. Как проверить, что реализованная система соответствует ранее разработанной архитектуре?",
         "Проверка архитектурного соответствия (Architecture Conformance Checking) осуществляется следующими методами:\n"
         "1) Трассировка требований: сопоставление реализованных классов и методов с матрицей функциональных и нефункциональных требований (FR/NFR);\n"
         "2) Статический анализ зависимостей: автоматизированный контроль графа импортов (инструменты import-linter, ArchUnit), исключающий "
         "запрещенные связи (например, обращение слоя данных к представлению напрямую);\n"
         "3) Сверка с диаграммами: попарное сопоставление реального кода с UML Component Diagram и UML Class Diagram;\n"
         "4) Архитектурный ревью-аудит (Architecture Review) с составлением протокола отклонений и обоснованием их целесообразности.")
    ]

    for q, a in questions_and_answers:
        add_body_p(doc, q, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a, bold_prefix="Ответ: ", indent=True)
        p_sp = doc.add_paragraph()
        p_sp.paragraph_format.space_after = Pt(2)

    # Раздел 13. Выводы
    add_header(doc, "13. Заключение и выводы", level=1)
    add_body_p(doc,
        "В ходе выполнения заданий пятого дня производственной практики были успешно решены все поставленные задачи по завершению "
        "разработки программных компонентов и их интеграции в целостный программный комплекс «TaskPulse»:\n"
        "1. Проведен комплексный аудит ранее созданных модулей (Auth, Tasks, TimeTracking), сформирована матрица готовности компонентов "
        "и устранены функциональные разрывы (добавлена фильтрация тикетов и алгоритм расчета Burndown спринта);\n"
        "2. Реализован архитектурный паттерн Facade в виде класса TaskPulseApp (src/app.py), обеспечивший централизованное внедрение "
        "зависимостей, безопасный сессионный контекст и разграничение прав доступа (RBAC);\n"
        "3. Создана единая точка входа (Single Entry Point) в файле src/main.py, поддерживающая как автоматизированную демонстрацию "
        "сквозных интеграционных сценариев, так и интерактивный CLI-интерфейс оператора;\n"
        "4. Успешно протестированы 5 обязательных пользовательских сценариев, подтвердивших безошибочную передачу данных между тремя "
        "независимыми модулями и соблюдение бизнес-правил (включая лимиты WIP и защиту паролей);\n"
        "5. Разработан набор автоматизированных интеграционных тестов (tests/test_integration_day5.py). Все 25 тестов проекта успешно "
        "пройдены (100% pass), а суммарное покрытие кодовой базы составило 81% (покрытие ядра фасада — 100%);\n"
        "6. Проведена сверка с архитектурными диаграммами Дня 3, подтвердившая полное соответствие спроектированной модели Component и Class Diagrams;\n"
        "7. Исходный код и документация сохранены в Git-репозитории и опубликованы на платформе GitHub.",
        bold_prefix="Итоги дня: ",
        indent=True
    )
    add_body_p(doc,
        "Полученные результаты полностью удовлетворяют требованиям технического задания на День 5 производственной практики "
        "и обеспечивают готовность программной системы к последующим этапам тестирования и развертывания.",
        indent=True
    )

    # Сохранение отчета
    report_dir = os.path.join(os.path.dirname(__file__), "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-5-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет успешно сохранен в: {report_path}")

    # Копирование на Рабочий стол
    desktop_dirs = [
        r"C:\Users\paha2\Desktop",
        r"C:\Users\paha2\OneDrive\Desktop"
    ]
    filename = "Отчет_Практика_День5_Коновалов_ИСП431.docx"

    copied = False
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, filename)
            try:
                shutil.copy2(report_path, dest)
                print(f"[+] Отчет скопирован на Рабочий стол: {dest}")
                copied = True
            except Exception as e:
                print(f"[!] Не удалось скопировать в {dest}: {e}")

    # Обновление иконок в проводнике Windows
    try:
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
        print("[+] Системный кэш проводника Windows успешно обновлен (SHChangeNotify).")
    except Exception as e:
        print(f"[!] Ошибка вызова SHChangeNotify: {e}")

    return report_path


if __name__ == "__main__":
    build_day5_report()
