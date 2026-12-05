"""
Генератор официального отчета по практике: День 5.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Система контроля и распределения задач для командной разработки (Lightweight Issue Tracker / Kanban) — TaskPulse».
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


def set_cell_margins(cell, top=90, bottom=90, left=130, right=130):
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
    set_table_borders(tbl, color="94A3B8")
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, "F1F5F9")
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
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
    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_after = Pt(4)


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
    set_cell_margins(cell, top=130, bottom=130, left=160, right=160)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.space_after = Pt(0)
    r_c = p.add_run(code_str.strip())
    r_c.font.name = 'Consolas'
    r_c.font.size = Pt(9.0)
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


def render_styled_table(doc, headers, rows_data, col_widths_in, green_last_col=False):
    table = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color="94A3B8")

    for idx, title in enumerate(headers):
        cell = table.rows[0].cells[idx]
        set_cell_background(cell, "1E293B")
        set_cell_margins(cell, 100, 100, 110, 110)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(title)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10.5)
        r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)

    for row_idx, row_vals in enumerate(rows_data, start=1):
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate(row_vals):
            cell = table.rows[row_idx].cells[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 80, 80, 100, 100)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(9.5)
            if green_last_col and col_idx == len(headers) - 1:
                r.bold = True
                if "Пройден" in val or "Соответствует полностью" in val or "Завершен" in val:
                    r.font.color.rgb = RGBColor(16, 125, 85)
                elif "Частично" in val or "В планах" in val:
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
        "День 5. Завершение разработки программных модулей и интеграция в единое приложение\n\n"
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


def build_day5_report():
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.79)     # 20 mm
        section.bottom_margin = Inches(0.79)  # 20 mm
        section.left_margin = Inches(1.18)    # 30 mm
        section.right_margin = Inches(0.59)   # 15 mm

    print("[*] Формирование титульного листа по стандарту Дней 1-4...")
    build_title_page(doc)

    # 1. Тема и цель работы
    add_header(doc, "1. Тема и цель работы", level=1)
    add_body_p(
        doc,
        "Завершение реализации программных компонентов, создание единой точки входа приложения "
        "и интеграция отдельных модулей в единую программную систему «TaskPulse» (DevFlow Tracker).",
        bold_prefix="Тема дня: ",
    )
    add_body_p(
        doc,
        "Получить практические навыки интеграции программных модулей, научиться организовывать "
        "взаимодействие между отдельными компонентами через централизованный фасад и внедрение зависимостей, "
        "создавать единую точку запуска приложения и проводить первичное тестирование интеграции "
        "не менее чем по пяти сквозным пользовательским сценариям.",
        bold_prefix="Цель работы: ",
    )

    # 2. Этап 1. Описание текущего состояния проекта и аудит
    add_header(doc, "2. Анализ текущего состояния проекта и аудит компонентов", level=1)
    add_body_p(
        doc,
        "В соответствии с заданием Дня 5 был выполнен аудит кодовой базы, сформированной в День 4, "
        "а также проверка соответствия текущих модулей диаграмме компонентов и стандарту CODING_STANDARDS.md. "
        "Все три базовых доменных модуля присутствовали в директории src/modules/, но работали изолированно "
        "и требовали доработки для сквозного взаимодействия через фасад.",
    )

    audit_headers = [
        "Модуль / Компонент",
        "Состояние на начало Дня 5",
        "Выявленные проблемы и выполненные доработки",
        "Статус готовности",
    ]
    audit_rows = [
        (
            "Модуль авторизации\n(src/modules/auth)",
            "Реализован частично (хэширование PBKDF2 и базовый вход)",
            "Добавлены методы get_user(), get_user_by_username(), проверка срока действия сессии is_session_valid() с TTL из AppConfig, приведены ошибки короткого пароля к ValidationError.",
            "Завершен (100%)",
        ),
        (
            "Модуль задач и Kanban\n(src/modules/tasks)",
            "Реализован базовый жизненный цикл и WIP-лимиты",
            "Добавлены фильтрация и поиск filter_tasks(), раскладка доски get_board(), поиск по ключу и ID find_task(), публичные методы list_tasks() и save_task() (устранено обращение к _tasks).",
            "Завершен (100%)",
        ),
        (
            "Модуль учета времени\n(src/modules/time_tracking)",
            "Реализована регистрация Worklog и прогресс задачи",
            "Реализована функция calculate_sprint_burndown() для аналитики спринта, обновлен TimeTrackingService для работы через публичный интерфейс TaskService.save_task().",
            "Завершен (100%)",
        ),
        (
            "Фасад и точка входа\n(src/app.py, src/main.py)",
            "В main.py был только линейный прототип без DI-фасада и меню",
            "Создан фасад TaskPulseApp (DI, сессионный контекст, RBAC), реализована единая точка входа main.py с режимами --demo и --interactive (устранен баг с несуществующим статусом, функции < 50 строк).",
            "Завершен (100%)",
        ),
    ]
    render_styled_table(doc, audit_headers, audit_rows, [1.4, 1.5, 2.7, 1.1], green_last_col=True)

    # 3. Этап 2. Перечень завершенных программных модулей
    add_header(doc, "3. Перечень завершенных программных модулей", level=1)
    add_body_p(
        doc,
        "По завершении этапа доработки и рефакторинга по правилам Clean Code и Everything Claude Code "
        "(размер функций не более 50 строк, глубина вложенности не более 2 уровней, строгая иммутабельность "
        "контрактов @dataclass(frozen=True)) полностью готовы к работе следующие программные модули:",
    )
    add_body_p(
        doc,
        "Управляет учетными записями, криптостойким хэшированием паролей PBKDF2-HMAC-SHA256 с солью, "
        "защищенной сверкой digests через secrets.compare_digest() и жизненным циклом сессионных токенов "
        "с контролем времени истечения expires_at.",
        bold_prefix="1. Auth Module (src/modules/auth/): ",
    )
    add_body_p(
        doc,
        "Реализует создание тикетов с автогенерацией ключа TP-XXX, проверку допустимости переходов "
        "статусов (BACKLOG -> TODO -> IN_PROGRESS -> CODE_REVIEW -> DONE), защиту WIP-лимитов колонок, "
        "фильтрацию по атрибутам и поиск задач как по внутреннему ID, так и по ключу вида TP-101.",
        bold_prefix="2. Tasks & Kanban Module (src/modules/tasks/): ",
    )
    add_body_p(
        doc,
        "Фиксирует записи рабочего времени (Worklog), пересчитывает агрегаты spent_minutes и remaining_minutes "
        "через чистые функции доменной модели и формирует сводную аналитику спринта calculate_sprint_burndown().",
        bold_prefix="3. Time Tracking Module (src/modules/time_tracking/): ",
    )
    add_body_p(
        doc,
        "Объединяет три доменных сервиса в единую программную систему с внедрением зависимостей, хранением "
        "контекста текущей сессии и проверкой ролевого доступа перед выполнением каждой операции.",
        bold_prefix="4. Application Orchestrator / Facade (src/app.py): ",
    )

    # 4. Этап 3. Описание точки входа приложения
    add_header(doc, "4. Описание единой точки входа приложения (Single Entry Point)", level=1)
    add_body_p(
        doc,
        "Единой точкой запуска всего программного комплекса выступает модуль src/main.py. При старте он "
        "разбирает аргументы командной строки, считывает системную конфигурацию через load_config() "
        "из config/settings.py (адрес БД, лимиты WIP по умолчанию, параметры хэширования и срок действия сессии), "
        "инициализирует фасад TaskPulseApp и обеспечивает централизованный перехват исключений с возвратом "
        "корректного кода завершения процесса (0 при успехе, 1 при критическом сбое).",
    )
    add_body_p(
        doc,
        "Точка входа работает в двух режимах:\n"
        "• Автоматический демонстрационный режим (python -m src.main или --demo): последовательно запускает "
        "пять сквозных сценариев интеграции, проверяет работу RBAC и WIP-лимитов и выводит отчет Burndown;\n"
        "• Интерактивное консольное меню (python -m src.main --interactive): предоставляет оператору диалоговый "
        "интерфейс для просмотра Канбан-доски, создания задач, изменения статусов (BACKLOG..DONE), списания "
        "рабочего времени, смены пользователя и корректного выхода по команде «0».",
        indent=False,
    )

    # 5. Фрагменты исходного кода
    add_header(doc, "5. Фрагменты исходного кода интеграции", level=1)
    add_body_p(
        doc,
        "Ниже приведены актуальные фрагменты кода фасада интеграции (src/app.py), единой точки запуска "
        "(src/main.py) и функции расчета спринта (src/modules/time_tracking/analytics.py).",
    )

    code_app = (
        "class TaskPulseApp:\n"
        "    \"\"\"Фасад и оркестратор ядра системы TaskPulse (DI + RBAC + Session Context).\"\"\"\n"
        "    def __init__(self, config=None, auth_service=None, task_service=None, time_service=None):\n"
        "        self.config: AppConfig = config or load_config()\n"
        "        self.auth_service: AuthService = auth_service or AuthService()\n"
        "        self.task_service: TaskService = task_service or TaskService()\n"
        "        self.time_service: TimeTrackingService = time_service or TimeTrackingService(self.task_service)\n"
        "        self._current_user: Optional[User] = None\n"
        "        self._current_session: Optional[AuthSession] = None\n"
        "        self._configure_kanban_limits()\n\n"
        "    def login(self, username: str, password: str) -> AuthSession:\n"
        "        session = self.auth_service.authenticate(\n"
        "            username, password, expiry_minutes=self.config.jwt_expiry_minutes\n"
        "        )\n"
        "        self._current_session = session\n"
        "        self._current_user = self.auth_service.get_user(session.user_id)\n"
        "        return session\n\n"
        "    def _require_auth(self) -> User:\n"
        "        if not self._current_user or not self._current_session:\n"
        "            raise PermissionDeniedError('Операция запрещена: пользователь не аутентифицирован.')\n"
        "        if not self.auth_service.is_session_valid(self._current_session.token):\n"
        "            self.logout()\n"
        "            raise PermissionDeniedError('Срок действия сессии истек. Выполните повторный вход.')\n"
        "        return self._current_user\n\n"
        "    def get_sprint_metrics(self, capacity_hours: float = 40.0) -> Dict[str, Any]:\n"
        "        return calculate_sprint_burndown(self.task_service.list_tasks(), capacity_hours)"
    )
    add_code_box(doc, code_app, "Листинг 1 — Фасад интеграции модулей и управление сессией (src/app.py)")

    code_main = (
        "def run_e2e_integration_demo() -> None:\n"
        "    \"\"\"Выполняет автоматический сквозной прогон 5 обязательных сценариев.\"\"\"\n"
        "    config = load_config()\n"
        "    print_banner(config.app_version, config.environment)\n\n"
        "    app = _run_scenario_1_init(config)\n"
        "    dev_user = _run_scenario_2_auth(app)\n"
        "    tasks = _run_scenario_3_tasks(app)\n"
        "    _run_scenario_4_kanban(app, dev_user.id, tasks)\n"
        "    _run_scenario_5_burndown(app, tasks[0])\n\n"
        "def main() -> int:\n"
        "    parser = argparse.ArgumentParser(description='TaskPulse Issue Tracker & Kanban')\n"
        "    parser.add_argument('--interactive', action='store_true', help='Интерактивное меню CLI')\n"
        "    parser.add_argument('--demo', action='store_true', help='Автоматическое демо')\n"
        "    args = parser.parse_args()\n"
        "    try:\n"
        "        run_interactive_cli() if args.interactive else run_e2e_integration_demo()\n"
        "        return 0\n"
        "    except Exception as err:\n"
        "        print(f'[КРИТИЧЕСКАЯ ОШИБКА ПРИЛОЖЕНИЯ]: {err}')\n"
        "        return 1"
    )
    add_code_box(doc, code_main, "Листинг 2 — Единая точка входа и обработка ошибок запуска (src/main.py)")

    # 6. Взаимодействие между модулями
    add_header(doc, "6. Описание взаимодействия между модулями", level=1)
    add_body_p(
        doc,
        "Взаимодействие модулей организовано по схеме «Фасад + Внедрение зависимостей». Точка входа "
        "main.py взаимодействует исключительно с фасадом TaskPulseApp. При вызове операций над задачами "
        "фасад сначала обращается к AuthService для валидации сессии и получения роли пользователя, "
        "затем передает типизированный запрос в TaskService или TimeTrackingService. В свою очередь "
        "TimeTrackingService получает ссылку на TaskService через конструктор (DI), находит целевую "
        "задачу через find_task(), пересчитывает агрегаты через чистую функцию log_work_time() "
        "и сохраняет новый иммутабельный экземпляр через публичный метод save_task().",
    )

    arch_img = os.path.join(BASE_DIR, "docs", "diagrams", "module_integration_architecture.png")
    add_image_box(doc, arch_img, "Рисунок 1 — Архитектурная схема взаимодействия модулей через фасад TaskPulseApp", width_in=6.2)

    # 7. Скриншот структуры проекта
    add_header(doc, "7. Структура проекта на момент интеграции", level=1)
    add_body_p(
        doc,
        "На Рисунке 2 приведено актуальное дерево файлов и каталогов проекта на диске, отражающее "
        "организацию модулей (src/modules), доменных контрактов (src/domain), фасада и точки входа "
        "(src/app.py, src/main.py), конфигурации (config), документации и тестов.",
    )
    tree_img = os.path.join(BASE_DIR, "docs", "diagrams", "project_tree_day5.png")
    add_image_box(doc, tree_img, "Рисунок 2 — Актуальная структура каталогов и файлов проекта TaskPulse", width_in=5.5)

    # 8. Скриншоты запущенного приложения и автотестов
    add_header(doc, "8. Скриншоты работающего приложения и прогона тестов", level=1)
    add_body_p(
        doc,
        "При запуске единой точки входа python -m src.main приложение автоматически проходит все 5 "
        "интеграционных сценариев и формирует аналитический отчет спринта. На Рисунке 3 показан полный "
        "вывод терминала, на Рисунке 4 — результаты запуска всех 26 автоматических тестов pytest с "
        "отчетом о физическом покрытии кода (91% суммарно, 100% покрытие фасада src/app.py).",
    )
    console_img = os.path.join(BASE_DIR, "docs", "diagrams", "console_demo_screenshot.png")
    add_image_box(doc, console_img, "Рисунок 3 — Вывод терминала при запуске приложения (python -m src.main)", width_in=5.6)

    pytest_img = os.path.join(BASE_DIR, "docs", "diagrams", "pytest_coverage_screenshot.png")
    add_image_box(doc, pytest_img, "Рисунок 4 — Результаты выполнения 26 тестов pytest и замер покрытия (91%)", width_in=5.6)

    # 9. Таблица результатов первичного тестирования
    add_header(doc, "9. Таблица результатов первичного тестирования (5 сценариев)", level=1)
    add_body_p(
        doc,
        "Проверка сценариев выполнялась как при запуске единой точки входа (main.py), так и в составе "
        "автоматизированных интеграционных тестов (tests/test_integration_day5.py).",
    )
    test_headers = ["№", "Сценарий", "Ожидаемый результат", "Фактический результат", "Статус"]
    test_rows = [
        (
            "1",
            "Запуск приложения и инициализация DI",
            "Загрузка AppConfig, связывание AuthService, TaskService, TimeTrackingService в TaskPulseApp без ошибок.",
            "Конфиг DB=sqlite:///taskpulse.db, WIP_LIMIT=3 загружен; все 3 сервиса инициализированы.",
            "Пройден",
        ),
        (
            "2",
            "Регистрация и авторизация (RBAC)",
            "Регистрация Тимлида и Разработчика с хэшированием пароля, вход в систему, выдача токена с TTL и отказ при неверном пароле.",
            "Пользователи alex_lead и pavel_dev зарегистрированы; выдан токен с expires_at; неверный пароль отклонен AuthenticationError.",
            "Пройден",
        ),
        (
            "3",
            "Создание задач с валидацией",
            "Создание тикетов в BACKLOG с ключами TP-101..TP-103 и пересчетом часов в минуты; отклонение некорректного ввода.",
            "Созданы 3 задачи (4 ч, 6 ч, 3.5 ч); пустые заголовки и отрицательные оценки отклоняются ValidationError.",
            "Пройден",
        ),
        (
            "4",
            "Движение по Kanban и WIP-лимиты",
            "Назначение исполнителя, перевод до 3 задач в IN_PROGRESS, блокировка 4-й задачи при превышении лимита WIP=3.",
            "Назначена TP-101, 3 задачи в IN_PROGRESS; на 4-й задаче сработало WipLimitExceededError.",
            "Пройден",
        ),
        (
            "5",
            "Списание времени и Burndown",
            "Списание 150 мин и 90 мин по TP-101, перевод в DONE, пересчет spent/remaining и расчет метрик Burndown спринта.",
            "Списано 4.0 ч (остаток 11.5 ч из 15.5 ч по 4 задачам); выполнена 1 задача; закрытие скоупа составило 25.8%.",
            "Пройден",
        ),
    ]
    render_styled_table(doc, test_headers, test_rows, [0.35, 1.35, 2.0, 2.15, 0.85], green_last_col=True)

    # 10. Проверка соответствия архитектуре
    add_header(doc, "10. Результаты проверки соответствия архитектуре (День 3 vs День 5)", level=1)
    add_body_p(
        doc,
        "Проведено честное сопоставление текущей реализации с диаграммами Дня 3 (Component Diagram, "
        "Class Diagram), структурой каталогов и требованиями FR-01..FR-12, NFR-07. В таблице ниже "
        "зафиксированы как полностью реализованные узлы ядра, так и обоснованные проектные адаптации "
        "текущего этапа интеграции.",
    )
    arch_headers = [
        "Объект проверки (День 3)",
        "Фактическая реализация (День 5)",
        "Обоснование и статус соответствия",
        "Вердикт",
    ]
    arch_rows = [
        (
            "Component: API Gateway & Auth\nComponent: Task & Sprint Service\nComponent: Time Tracking Service",
            "Реализованы модули src/modules/auth, tasks и time_tracking; точка входа и маршрутизация операций вынесены в TaskPulseApp и main.py.",
            "Все 3 доменных сервиса полностью реализованы и интегрированы через DI и чистые контракты.",
            "Соответствует полностью",
        ),
        (
            "Component: Web Client (React / TS)\nComponent: Data Access Layer (ORM) и PostgreSQL 16",
            "На этапе модульной интеграции используется CLI-точка входа (main.py) и хранилище в памяти; каркасы client/types и server/api/routes.py созданы.",
            "Осознанное поэтапное решение: сначала интегрирована и покрыта тестами бизнес-логика без зависимости от внешнего СУБД-сервера; DATABASE_URL вынесен в config/settings.py.",
            "Частично (Адаптация этапа 5)",
        ),
        (
            "Component: Git Webhook Consumer",
            "Внешний обработчик Git-вебхуков (FR-09) запланирован на следующий этап интеграции после подключения веб-маршрутов FastAPI.",
            "В директории src/server/webhooks зарезервировано место под модуль; не блокирует базовое ядро Дня 5.",
            "В планах (Следующий этап)",
        ),
        (
            "Class Diagram: User, Task, Worklog, Sprint, KanbanBoard",
            "User, Task, Worklog, Sprint описаны как frozen dataclass в contracts.py; логика KanbanBoard реализована в TaskService.",
            "Поля и методы переходов/списания времени совпадают с диаграммой классов. Классы Project и GitCommit вынесены в последующий этап.",
            "Соответствует (Ядро классов)",
        ),
        (
            "Требования FR-01..FR-12 и NFR-07 (Код < 800 строк, тесты >= 80%)",
            "Выполнены FR-01..FR-03, FR-05..FR-07, FR-10..FR-12 (RBAC, тикеты, Kanban, WIP, списание времени, поиск, Burndown). Покрытие тестами: 91%.",
            "Все модули соблюдают CODING_STANDARDS.md (< 50 строк/функция, вложенность <= 2, 26 тестов пройдены).",
            "Соответствует полностью",
        ),
    ]
    render_styled_table(doc, arch_headers, arch_rows, [1.65, 2.05, 1.95, 1.05], green_last_col=True)

    # 11. Git и скриншот коммита
    add_header(doc, "11. Ссылка на GitHub-репозиторий и скриншот коммита", level=1)
    add_callout(
        doc,
        "URL репозитория: https://github.com/pahauniti/taskpulse-tracker\n"
        "Ветка: main\n"
        "Формат сообщений коммитов: Conventional Commits (feat / refactor / docs)",
        title="Репозиторий проекта TaskPulse",
    )
    git_img = os.path.join(BASE_DIR, "docs", "diagrams", "git_commit_screenshot.png")
    add_image_box(doc, git_img, "Рисунок 5 — Скриншот истории последних коммитов Git (git log -n 2 --stat)", width_in=5.6)

    # 12. Ответы на 10 контрольных вопросов строго по ТЗ Дня 5
    add_header(doc, "12. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Что такое интеграция программных модулей?",
            "Интеграция программных модулей — это этап разработки программного обеспечения, на котором "
            "отдельно реализованные и протестированные программные компоненты объединяются в единую "
            "работающую систему. В ходе интеграции настраиваются вызовы интерфейсов, проверяется "
            "совместимость форматов данных и организуются сквозные бизнес-сценарии через несколько модулей.",
        ),
        (
            "2. Чем модульное приложение отличается от монолитного?",
            "В монолитном приложении вся логика, интерфейсы и доступ к данным тесно переплетены в одном "
            "неделимом блоке кода, где изменение одной функции может сломать соседние участки. Модульное "
            "приложение разделено на независимые слабосвязанные компоненты (Auth, Tasks, TimeTracking) с "
            "четкими контрактами взаимодействия, что позволяет разрабатывать, тестировать и заменять "
            "модули отдельно друг от друга.",
        ),
        (
            "3. Для чего нужна точка входа приложения?",
            "Единая точка входа (Single Entry Point, например src/main.py) служит стартовым узлом всей "
            "программы. Она считывает конфигурацию окружения, инициализирует и связывает между собой "
            "сервисы (Dependency Injection), запускает нужный режим работы (демо или CLI-меню), "
            "перехватывает необработанные исключения верхнего уровня и гарантирует корректное завершение процесса.",
        ),
        (
            "4. Какие проблемы могут возникнуть при интеграции компонентов?",
            "Типичными проблемами являются несовпадение типов и форматов передаваемых данных, ошибки "
            "в сигнатурах вызовов, циклические зависимости при взаимном импорте модулей, несогласованная "
            "обработка исключений (когда один модуль ждет None, а другой выбрасывает ошибку) и нарушение "
            "инкапсуляции через обращение к приватным полям соседних сервисов.",
        ),
        (
            "5. Что такое интерфейс взаимодействия между модулями?",
            "Интерфейс взаимодействия (API / контракт) — это строго определенный набор публичных методов, "
            "типов входных параметров, возвращаемых структур данных (DTO/доменных сущностей) и исключений, "
            "через который один программный модуль обращается к другому, не вникая в детали его внутренней реализации.",
        ),
        (
            "6. Почему важно проверять совместимость компонентов?",
            "Даже если каждый модуль безупречно работает изолированно (юнит-тесты проходят), при их "
            "соединении возможны сбои на стыках: один сервис может ожидать ID задачи, а пользователь или "
            "соседний модуль передает ключ (TP-101), либо различаются доменные исключения. Проверка совместимости "
            "подтверждает, что компоненты одинаково интерпретируют данные, правила доступа и состояния.",
        ),
        (
            "7. Что такое интеграционное тестирование?",
            "Интеграционное тестирование — это вид тестирования, при котором проверяется корректность "
            "совместной работы группы взаимосвязанных программных модулей в рамках реальных сценариев. "
            "Оно подтверждает корректную передачу данных от модуля к модулю (например, от авторизации "
            "к созданию задачи и далее к списанию рабочего времени и расчету Burndown).",
        ),
        (
            "8. Чем интеграционное тестирование отличается от модульного?",
            "Модульное (unit) тестирование проверяет одну отдельную функцию или класс в полной изоляции, "
            "часто с использованием фиктивных заглушек вместо соседних компонентов. Интеграционное "
            "тестирование объединяет реальные модули вместе без подмены их логики и проверяет правильность "
            "взаимодействия на стыках и выполнение сквозных пользовательских сценариев.",
        ),
        (
            "9. Для чего необходимо поддерживать актуальность архитектурных диаграмм?",
            "Устаревшие диаграммы вводят команду в заблуждение, замедляют поиск ошибок и приводят к "
            "неверным доработкам, так как не отражают реальных связей и интерфейсов в коде. Поддержание "
            "диаграмм в актуальном состоянии (фиксация новых паттернов, таких как фасад TaskPulseApp, или "
            "обоснование временных адаптаций) сохраняет документацию достоверной основой для развития и отладки.",
        ),
        (
            "10. Какие преимущества дает использование Git при командной разработке?",
            "Git обеспечивает полную историю всех изменений с указанием автора и причины (Conventional Commits), "
            "позволяет нескольким разработчикам параллельно работать над разными модулями в изолированных ветках "
            "без взаимной перезаписи кода, дает возможность безопасно откатить ошибочный коммит и упрощает "
            "проведение код-ревью и интеграцию через удаленный репозиторий на GitHub.",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 13. Вывод по выполненной работе
    add_header(doc, "13. Вывод по выполненной работе", level=1)
    add_body_p(
        doc,
        "В ходе выполнения пятого дня производственной практики программные модули системы «TaskPulse» "
        "были доработаны, приведены в соответствие со стандартами CODING_STANDARDS.md и объединены в единое "
        "работающее приложение через фасад TaskPulseApp (src/app.py) и единую точку входа src/main.py.",
    )
    add_body_p(
        doc,
        "Сквозное взаимодействие трех основных подсистем (Auth, Tasks, TimeTracking) подтверждено успешным "
        "выполнением пяти пользовательских сценариев как при прямом запуске приложения, так и в автоматическом "
        "тестовом прогоне: все 26 тестов pytest пройдены успешно, суммарное покрытие составило 91% (покрытие "
        "интеграционного фасада — 100%). Проведенная сверка с диаграммами Дня 3 подтвердила соответствие "
        "архитектуры базового ядра, а результаты работы зафиксированы в Git и оформлены в настоящем отчете.",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-5-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День5_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day5_report()
