"""
Генератор официального отчета по практике: День 7.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Обработка исключительных ситуаций, создание собственных исключений и валидация данных».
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


def set_cell_margins(cell, top=85, bottom=85, left=115, right=115):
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
        set_cell_margins(cell, 90, 90, 95, 95)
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
                if "Пройден" in val:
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
        "День 7. Обработка исключительных ситуаций, создание собственных исключений и валидация данных\n\n"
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


def build_day7_report():
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.79)
        section.bottom_margin = Inches(0.79)
        section.left_margin = Inches(1.18)
        section.right_margin = Inches(0.59)

    print("[*] Формирование титульного листа Дня 7...")
    build_title_page(doc)

    # 1. Тема и цель работы
    add_header(doc, "1. Тема и цель работы", level=1)
    add_body_p(
        doc,
        "Разработка механизмов обработки ошибок и исключительных ситуаций, построение иерархии "
        "пользовательских классов исключений и централизованной валидации данных в ПО «TaskPulse».",
        bold_prefix="Тема дня: ",
    )
    add_body_p(
        doc,
        "Получить практические навыки проектирования и внедрения системы обработки исключительных ситуаций, "
        "создать логичную иерархию собственных классов исключений с разделением технического и пользовательского "
        "сообщений, реализовать комплексную валидацию входных данных и бизнес-ограничений, обеспечить устойчивость "
        "приложения с освобождением ресурсов и обновить архитектурные UML-диаграммы.",
        bold_prefix="Цель работы: ",
    )

    # 2. Этап 1. Описание и таблица исключительных ситуаций
    add_header(doc, "2. Анализ и таблица возможных исключительных ситуаций", level=1)
    add_body_p(
        doc,
        "В процессе анализа предметной области трекера задач и канбан-доски TaskPulse были изучены восемь "
        "основных источников исключительных ситуаций: ошибки пользовательского ввода, отсутствие обязательных "
        "параметров, ошибки доступа к файлам журнала/конфигурации, недоступность хранилища/БД, нарушения "
        "бизнес-правил, межмодульные конфликты, нарушения прав доступа и неожиданные сбои среды выполнения. "
        "В таблице ниже систематизированы 9 характерных ситуаций проекта.",
    )
    ex_headers = ["ID", "Исключительная ситуация", "Причина возникновения", "Ожидаемая реакция системы"]
    ex_rows = [
        ("EX-01", "Пустое поле ввода или None", "Пользователь не указал заголовок тикета, логин или передал пустую строку.", "ValidationError: отказ в операции, вывод понятного сообщения, запись WARNING в лог."),
        ("EX-02", "Некорректный тип или формат", "Передан bool вместо числа, нечисловой ввод в CLI, email без '@' или NaN/Inf.", "ValidationError: отклонение на границе валидатора без обрушения программы."),
        ("EX-03", "Выход за допустимый диапазон", "Логин > 50 симв., пароль > 128 симв., оценка > 1000 ч или списание > 1440 мин.", "ValidationError с указанием допустимых границ поля."),
        ("EX-04", "Обращение к отсутствующему объекту", "Попытка перевести задачу по несуществующему ключу TP-999 или назначить призрака.", "NotFoundError (NOT_FOUND): сообщение о том, что запись не найдена."),
        ("EX-05", "Ошибка аутентификации и сессии", "Ввод неверного пароля либо обращение с истекшим сроком действия токена (TTL).", "AuthenticationError / PermissionDeniedError, логирование без раскрытия пароля."),
        ("EX-06", "Нарушение прав доступа (RBAC)", "Попытка роли OBSERVER создать/переместить задачу или списать трудозатраты.", "PermissionDeniedError: блокировка мутации, запись WARNING в application.log."),
        ("EX-07", "Нарушение бизнес-правил Kanban/Worklog", "Превышение WIP-лимита колонки, недопустимый прыжок статуса, списание в DONE или дубликат email.", "BusinessRuleError (WipLimitExceededError / ConflictError / InvalidStatusTransitionError)."),
        ("EX-08", "Ошибка доступа к файлу / хранилищу", "Указан путь директории или защищенная папка вместо файла application.log / БД.", "StorageError: технический путь в деталях, безопасное user_message пользователю."),
        ("EX-09", "Неожиданное исключение выполнения", "Внезапный внутренний сбой (RuntimeError / OSError) внутри сценария.", "Глобальный перехват в main(), запись stacktrace в лог, очистка в finally, безопасный выход (code 1)."),
    ]
    render_styled_table(doc, ex_headers, ex_rows, [0.6, 1.55, 2.25, 2.3])

    # 3. Этап 2. Механизмы обработки исключений в Python
    add_header(doc, "3. Механизмы обработки исключений в Python (в контексте проекта)", level=1)
    add_body_p(
        doc,
        "В программном комплексе задействованы все базовые и продвинутые конструкции обработки исключений языка Python 3.12:",
    )
    add_body_p(
        doc,
        "Оборачивает потенциально опасные операции: разбор ввода пользователя, открытие файлового потока лога, вызовы фасада TaskPulseApp в _execute_cli_action() и глобальном main().",
        bold_prefix="• Конструкция try: ",
    )
    add_body_p(
        doc,
        "Обеспечивает дифференцированный перехват: сначала контролируемые DomainError (логируются с кодом error_code и показывают user_message), затем ошибки парсинга (ValueError, OverflowError, TypeError), и последним — общий Exception с сокрытием технических сведений от пользователя.",
        bold_prefix="• Конструкция except (аналог catch): ",
    )
    add_body_p(
        doc,
        "Гарантирует выполнение завершающих операций освобождения ресурсов при любом исходе. В app.shutdown(), logger.close_logging() и main() блок finally сбрасывает буферы и закрывает все файловые дескрипторы application.log.",
        bold_prefix="• Конструкция finally: ",
    )
    add_body_p(
        doc,
        "Используется валидаторами (validators.py) и сервисами для явной генерации типизированного исключения и проброса цепочки причин (raise StorageError(...) from err).",
        bold_prefix="• Оператор raise (аналог throw): ",
    )
    add_body_p(
        doc,
        "Реализована в функции main() (src/main.py): централизованно ловит неперехваченные сбои, записывает полный traceback (exc_info=True) в журнал, выводит нейтральное уведомление и завершает процесс с кодом 1.",
        bold_prefix="• Глобальная обработка исключений: ",
    )

    # 4. Этап 3. Собственные классы исключений
    add_header(doc, "4. Иерархия пользовательских классов исключений", level=1)
    add_body_p(
        doc,
        "Модуль src/domain/exceptions.py модернизирован: базовый класс DomainError содержит поля error_code, "
        "техническое описание message/details (только для журнала) и безопасное сообщение user_message (для вывода "
        "пользователю). Создана трехуровневая иерархия из 9 специализированных классов-наследников.",
    )
    cls_headers = ["Класс исключения", "Родитель", "Код (error_code)", "Назначение в системе TaskPulse"]
    cls_rows = [
        ("DomainError", "Exception", "DOMAIN_ERROR", "Базовый корень иерархии с безопасным разделением message и user_message."),
        ("ValidationError", "DomainError", "VALIDATION_ERROR", "Ошибки входных данных: пустые поля, неверный тип, формат, выход за диапазон."),
        ("NotFoundError", "DomainError", "NOT_FOUND", "Отсутствие запрашиваемого тикета (TP-999) или пользователя по ID."),
        ("AuthenticationError", "DomainError", "AUTHENTICATION_ERROR", "Неверный пароль или неизвестный логин при входе."),
        ("PermissionDeniedError", "DomainError", "PERMISSION_DENIED", "Отказ по ролевой модели RBAC (OBSERVER, гость, истекший токен)."),
        ("BusinessRuleError", "DomainError", "BUSINESS_RULE_VIOLATION", "Промежуточный базовый класс нарушений доменной логики."),
        ("WipLimitExceededError", "BusinessRuleError", "WIP_LIMIT_EXCEEDED", "Превышение лимита параллельных задач в колонках Канбан-доски."),
        ("InvalidStatusTransitionError", "BusinessRuleError", "INVALID_STATUS_TRANSITION", "Недопустимый переход между статусами жизненного цикла тикета."),
        ("ConflictError", "BusinessRuleError", "STATE_CONFLICT", "Дубликат логина/email при регистрации или попытка списания времени в статус DONE."),
        ("StorageError", "DomainError", "STORAGE_ERROR", "Сбой доступа к файлу журнала application.log, хранилищу или БД (OSError)."),
    ]
    render_styled_table(doc, cls_headers, cls_rows, [1.65, 1.25, 1.45, 2.35])

    # 5. Фрагменты исходного кода
    add_header(doc, "5. Фрагменты исходного кода обработки исключений и валидации", level=1)
    code_ex = (
        "class DomainError(Exception):\n"
        "    default_code: str = 'DOMAIN_ERROR'\n"
        "    def __init__(self, message: str, *, error_code=None, user_message=None, details=None):\n"
        "        super().__init__(message)\n"
        "        self.message = message\n"
        "        self.error_code = error_code or self.default_code\n"
        "        self.user_message = user_message or message\n"
        "        self.details = dict(details) if details else {}\n\n"
        "class NotFoundError(DomainError): default_code = 'NOT_FOUND'\n"
        "class BusinessRuleError(DomainError): default_code = 'BUSINESS_RULE_VIOLATION'\n"
        "class ConflictError(BusinessRuleError): default_code = 'STATE_CONFLICT'\n"
        "class StorageError(DomainError):\n"
        "    default_code = 'STORAGE_ERROR'\n"
        "    default_user_message = 'Временная ошибка доступа к хранилищу данных.'"
    )
    add_code_box(doc, code_ex, "Листинг 1 — Иерархия пользовательских классов исключений (src/domain/exceptions.py)")

    code_val_main = (
        "def _execute_cli_action(handler, choice: str, app: TaskPulseApp) -> None:\n"
        "    try:\n"
        "        handler(app)\n"
        "    except DomainError as err:\n"
        "        logger.error('CLI domain error [%s]: %s', err.error_code, err.message)\n"
        "        print(f'[ОШИБКА {err.error_code}]: {err.user_message}')\n"
        "    except (ValueError, OverflowError, TypeError) as err:\n"
        "        logger.warning('CLI input parsing error on command %s: %s', choice, err)\n"
        "        print('[ОШИБКА ВВОДА]: Некорректный числовой или текстовый формат данных.')\n"
        "    except Exception:\n"
        "        logger.critical('Unexpected error in CLI command %s', choice, exc_info=True)\n"
        "        print('[ОШИБКА]: Произошел внутренний сбой операции. Подробности записаны в журнал.')\n"
        "...\n"
        "def main() -> int:\n"
        "    try:\n"
        "        run_interactive_cli() if args.interactive else run_e2e_integration_demo()\n"
        "        return 0\n"
        "    except Exception:\n"
        "        logger.critical('Unhandled critical failure in main()', exc_info=True)\n"
        "        print('[КРИТИЧЕСКАЯ ОШИБКА]: Произошел сбой приложения. Подробности записаны в журнал.')\n"
        "        return 1\n"
        "    finally:\n"
        "        close_logging()"
    )
    add_code_box(doc, code_val_main, "Листинг 2 — Изоляция ошибок, маскировка деталей и блок finally (src/main.py)")

    # 6. Этап 5. Механизм валидации данных
    add_header(doc, "6. Механизм комплексной валидации данных (src/domain/validators.py)", level=1)
    add_body_p(
        doc,
        "Все входные проверки сведены в единый модуль src/domain/validators.py (функции "
        "require_non_empty_string, validate_optional_text, validate_number_range, validate_email_address, "
        "validate_password_strength). Такой подход гарантирует проверку обязательности, типов (включая "
        "блокировку bool вместо чисел), длины строк, диапазонов, форматов, уникальности и бизнес-правил.",
    )
    val_headers = ["Поле / Сущность", "Правило проверки", "Реакция при нарушении"]
    val_rows = [
        ("Имя пользователя (username)", "Не пустая строка, без крайних пробелов, длина 3..50 символов, уникальность.", "ValidationError или ConflictError при дубликате."),
        ("Электронная почта (email)", "Строка 5..120 симв., regex RFC-формата, нижний регистр, уникальность.", "ValidationError ('Некорректный адрес') или ConflictError."),
        ("Пароль (password)", "Строка от 6 до 128 символов, запрет паролей из одних пробелов.", "ValidationError без вывода пароля в ошибку или лог."),
        ("Заголовок / Описание тикета", "Заголовок: обязательная строка 3..200 симв.; Описание: строка <= 2000 симв.", "ValidationError с указанием допустимой длины."),
        ("Оценка часов / Worklog мин.", "Конечное число (не bool, не NaN/Inf): часы 0.02..1000, минуты int 1..1440.", "ValidationError; списание в DONE вызывает ConflictError."),
        ("WIP-лимит / Емкость спринта", "WIP: целое число 0..100; Емкость: конечное число 0.0..10000.0.", "ValidationError ('должно находиться в диапазоне...')."),
    ]
    render_styled_table(doc, val_headers, val_rows, [1.85, 2.7, 2.15])

    # 7. Этап 6. Таблица тестирования и скриншоты ошибок + логов
    add_header(doc, "7. Результаты тестирования 8 сценариев обработки исключений", level=1)
    add_body_p(
        doc,
        "Для подтверждения устойчивости разработаны автоматические тесты tests/test_exceptions_and_validation_day7.py "
        "по всем 8 регламентированным сценариям и выполнен интерактивный стресс-прогон в консоли CLI.",
    )
    test_headers = ["№", "Сценарий", "Ожидаемый результат", "Фактический результат", "Статус"]
    test_rows = [
        ("1", "Передача пустых данных", "ValidationError при пустом логине или заголовке тикета.", "Выброшено ValidationError ('обязательно для заполнения'), приложение продолжило работу.", "Пройден"),
        ("2", "Неправильный тип данных", "Отказ при передаче int вместо логина или bool вместо числа часов/минут.", "Выброшено ValidationError с точным указанием ошибки типа.", "Пройден"),
        ("3", "Выход за допустимые пределы", "Отклонение логина >50, пароля >128, оценки >1000 ч, списания >1440 мин.", "Все граничные превышения заблокированы ValidationError.", "Пройден"),
        ("4", "Некорректный формат данных", "Отклонение невалидного email и нечисловых float('nan'), float('inf').", "Переданы в валидатор -> немедленный отказ ValidationError.", "Пройден"),
        ("5", "Обращение к отсутствующему объекту", "Выброс NotFoundError при поиске несуществующей задачи TP-999 и пользователя.", "Выброшено NotFoundError (код NOT_FOUND), запись ERROR в application.log.", "Пройден"),
        ("6", "Недостаточно прав и конфликт состояния", "PermissionDeniedError для OBSERVER и ConflictError при списании в DONE.", "Операции заблокированы; в CLI показано понятное предупреждение [STATE_CONFLICT].", "Пройден"),
        ("7", "Сбой доступа к внешнему файлу лога", "Перехват OSError и обертка в StorageError без раскрытия системного пути.", "Выброшено StorageError (STORAGE_ERROR), user_message не содержит путь папки.", "Пройден"),
        ("8", "Искусственное критическое исключение", "Глобальный перехват в main(), запись stacktrace в лог, очистка в finally, сокрытие деталей.", "Возвращен код 1; секретная строка не попала в консоль, но записана в CRITICAL лог; хендлеры закрыты.", "Пройден"),
    ]
    render_styled_table(doc, test_headers, test_rows, [0.35, 1.5, 1.85, 2.2, 0.8], highlight_last_col=True)

    err_cli_img = os.path.join(BASE_DIR, "docs", "diagrams", "console_errors_day7.png")
    add_image_box(
        doc,
        err_cli_img,
        "Рисунок 1 — Работа интерактивного CLI при возникновении ошибок валидации, NotFoundError и ConflictError без сбоя",
        width_in=6.0,
    )

    log_img = os.path.join(BASE_DIR, "docs", "diagrams", "application_log_day7.png")
    add_image_box(
        doc,
        log_img,
        "Рисунок 2 — Реальные записи исключительных ситуаций в журнале application.log",
        width_in=5.9,
    )

    pytest_img = os.path.join(BASE_DIR, "docs", "diagrams", "pytest_day7_screenshot.png")
    add_image_box(
        doc,
        pytest_img,
        "Рисунок 3 — Результаты автоматического тестирования в pytest (42 passed, 91% coverage)",
        width_in=5.6,
    )

    # 8. Этап 7. Обновленные архитектурные диаграммы
    add_header(doc, "8. Обновленные архитектурные UML-диаграммы", level=1)
    add_body_p(
        doc,
        "В соответствии с этапом 7 задания актуализированы ключевые UML-диаграммы проекта: на диаграмму классов "
        "(class.png) добавлена полная иерархия классов исключений DomainError и фасад с валидаторами; на диаграмму "
        "компонентов (component.png) добавлены компоненты Validation & Exception Core и Logging & Masking Engine; "
        "на диаграмме деятельности (activity.png) отражена ветвь отклонения невалидных данных с записью в лог; "
        "на диаграмме кооперации (communication.png) показан сценарий перехвата и безопасного ответа пользователю.",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "diagrams", "class.png"),
        "Рисунок 4 — Обновленная UML Диаграмма классов (домен + фасад + иерархия DomainError)",
        width_in=6.1,
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "diagrams", "component.png"),
        "Рисунок 5 — Обновленная UML Диаграмма компонентов (с подсистемами валидации и логирования)",
        width_in=6.1,
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "diagrams", "activity.png"),
        "Рисунок 6 — Обновленная UML Диаграмма деятельности (ветвление обработки исключений и блок finally)",
        width_in=6.0,
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "diagrams", "communication.png"),
        "Рисунок 7 — Обновленная UML Диаграмма кооперации (взаимодействие при генерации и логировании исключения)",
        width_in=6.0,
    )

    # 9. Этап 8. GitHub и скриншот коммита
    add_header(doc, "9. Ссылка на GitHub-репозиторий и скриншот коммита", level=1)
    add_callout(
        doc,
        "URL репозитория: https://github.com/pahauniti/taskpulse-tracker\n"
        "Ветка: main\n"
        "Коммит реализации: a0095cb feat: implement exception handling and validation",
        title="Фиксация Дня 7 в системе контроля версий Git",
    )
    add_image_box(
        doc,
        os.path.join(BASE_DIR, "docs", "diagrams", "git_commit_day7_screenshot.png"),
        "Рисунок 8 — Скриншот выполненного коммита Дня 7 (git log -n 2 --stat)",
        width_in=5.7,
    )

    # 10. Ответы на 12 контрольных вопросов строго по ТЗ Дня 7
    add_header(doc, "10. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Что такое исключительная ситуация?",
            "Исключительная ситуация — это нештатное событие или ошибка, возникающая во время выполнения "
            "программы и нарушающая её нормальный ход исполнения (например, отсутствие объекта, неверный формат "
            "данных или невозможность открыть файл журнала).",
        ),
        (
            "2. Чем исключение отличается от обычной ошибки?",
            "Синтаксическая ошибка не позволяет программе даже запуститься на уровне парсера, а логическая "
            "ошибка выполняется тихо и дает неправильный результат. Исключение (Exception) — это специальный "
            "объект времени выполнения, который можно перехватить, проанализировать, записать в лог и корректно "
            "обработать без аварийного падения всего приложения.",
        ),
        (
            "3. Для чего используется конструкция try-catch?",
            "Конструкция try-except (в C#/Java — try-catch) позволяет изолировать потенциально опасный участок кода "
            "внутри блока try и определить контролируемую реакцию в блоке except при возникновении сбоя, тем самым "
            "предотвращая неконтролируемое завершение программы.",
        ),
        (
            "4. Какую задачу выполняет блок finally?",
            "Блок finally гарантированно выполняется в любом случае после завершения блока try и обработчиков except — "
            "независимо от того, возникло ли исключение. Он используется для освобождения ресурсов: закрытия файлов "
            "журналов (close_logging()), соединений с базой данных и завершения сессий.",
        ),
        (
            "5. Для чего создаются пользовательские классы исключений?",
            "Пользовательские классы исключений (NotFoundError, ConflictError, WipLimitExceededError и др.) "
            "привязывают обработку ошибок к бизнес-логике конкретного проекта, позволяют разделять причины сбоев "
            "при перехвате и несут доменные атрибуты (код ошибки, безопасное user_message и детали контекста).",
        ),
        (
            "6. Что такое иерархия исключений?",
            "Иерархия исключений — это дерево наследования классов ошибок от общего базового класса (в TaskPulse — "
            "DomainError(Exception)) к более частным категориям (BusinessRuleError -> WipLimitExceededError). "
            "Она позволяет либо ловить узкую ошибку точечно, либо обработать всю ветку доменных ошибок одним блоком except DomainError.",
        ),
        (
            "7. Что такое валидация данных?",
            "Валидация данных — это процедура проверки соответствия поступающих в систему значений установленным "
            "правилам корректности (обязательность, длина строки, формат email, допустимый числовой диапазон) "
            "до начала их обработки бизнес-логикой.",
        ),
        (
            "8. Чем валидация отличается от проверки типов данных?",
            "Проверка типов устанавливает лишь принадлежность значения к базовому типу (например, что estimated_hours "
            "является float, а не str). Валидация идет глубже и проверяет семантическую пригодность значения: что число "
            "не равно NaN/Inf, находится в интервале 0.02..1000 часов и не является булевым типом.",
        ),
        (
            "9. Почему нельзя показывать пользователю полное техническое описание исключения?",
            "Технические сообщения и стектрейсы (traceback) часто содержат пути файловой системы сервера, SQL-запросы, "
            "названия библиотек и фрагменты конфиденциальных данных, что помогает злоумышленникам при атаках (Information "
            "Disclosure) и пугает обычного пользователя. Технические детали должны уходить только в защищенный лог.",
        ),
        (
            "10. Как логирование помогает анализировать исключительные ситуации?",
            "При перехвате исключения в журнал записывается точная временная метка, уровень (ERROR/CRITICAL), код "
            "ошибки, контекстные параметры (без секретов) и полный стек вызовов (exc_info=True). Это позволяет "
            "разработчику воспроизвести и устранить сбой, произошедший у пользователя без отладчика.",
        ),
        (
            "11. Что такое бизнес-валидация?",
            "Бизнес-валидация проверяет соблюдение правил и ограничений предметной области, которые зависят не "
            "только от формата поля, но и от состояния системы: запрет списания времени в статус DONE (ConflictError), "
            "проверка лимитов WIP на доске, проверка уникальности email и ролевых прав RBAC.",
        ),
        (
            "12. Почему обработка исключений должна учитывать архитектуру приложения?",
            "Каждый архитектурный слой отвечает за свой уровень абстракции: низкоуровневый слой инфраструктуры "
            "переводит OSError в StorageError, сервисный слой генерирует доменные ошибки, фасад координирует "
            "проверки между модулями, а точка входа (main.py) централизует логирование и формирует безопасный "
            "ответ пользователю без нарушения разделения ответственности (Separation of Concerns).",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 11. Выводы
    add_header(doc, "11. Вывод по выполненной работе", level=1)
    add_body_p(
        doc,
        "В ходе седьмого дня практики система «TaskPulse» оснащена полноценной архитектурой обработки "
        "исключительных ситуаций и валидации данных. Расширена иерархия пользовательских исключений в "
        "src/domain/exceptions.py (9 специализированных классов во главе с DomainError и безопасным разделением "
        "message/user_message), создан централизованный модуль валидации src/domain/validators.py и внедрены "
        "блоки try/except/finally во всех ключевых компонентах и единой точке входа main.py.",
    )
    add_body_p(
        doc,
        "Корректность работы всех механизмов подтверждена тестированием 8 сценариев исключительных ситуаций "
        "(все 42 автотеста pytest пройдены успешно, покрытие кода — 91%, покрытие исключений и фасада — 100%). "
        "На основании внесенных изменений обновлены UML-диаграммы классов, компонентов, деятельности и "
        "кооперации, а изменения зафиксированы в репозитории Git.",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-7-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет Дня 7 сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День7_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day7_report()
