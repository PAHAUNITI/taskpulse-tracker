"""
Генератор официального отчета по практике: День 13.
Студент: Коновалов П.С., группа ИСП 431.
Тема: «Управление версиями, стратегии ветвления и подготовка релиза v1.0».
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
                if any(k in val for k in ("Выполнено", "Passed", "Merged", "Опубликован", "Активна")):
                    r.font.color.rgb = RGBColor(16, 125, 85)
                elif "Конфликт" in val or "Closed" in val:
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
        "День 13. Управление версиями, стратегии ветвления\n"
        "и подготовка релиза v1.0\n\n"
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

    add_header(doc, "2.1. Системы контроля версий и базовые сущности Git", level=2)
    add_body_p(
        doc,
        "Система контроля версий (VCS — Version Control System) предназначена для фиксации истории "
        "изменений исходного кода, отката к стабильным состояниям, анализа авторства правок и "
        "организации параллельной работы нескольких разработчиков без перезаписи чужого кода. "
        "Централизованные VCS (SVN, CVS) хранят единую историю на центральном сервере: при потере "
        "сети коммиты и просмотр истории невозможны. Распределённые VCS (Git, Mercurial) копируют "
        "полноценный локальный репозиторий с историей и ветками на компьютер каждого разработчика, "
        "обеспечивая автономность, высокую скорость ветвления и устойчивость к сбоям сервера.",
    )
    add_body_p(
        doc,
        "В модели Git проект опирается на пять фундаментальных сущностей: Repository (хранилище "
        "объектов, веток, тегов и полной истории коммитов), Commit (неизменяемый снимок состояния "
        "файлов с контрольной суммой SHA-1 и ссылкой на родительский коммит), Branch (облегчённый "
        "указатель на коммит, позволяющий изолировать разработку фич), Merge (операция объединения "
        "истории двух веток) и Tag (зафиксированная метка на конкретном коммите, чаще всего для "
        "маркировки релизов). Локальный репозиторий располагается на рабочей машине разработчика, а "
        "удалённый (GitHub, GitLab) выступает общим узлом синхронизации, хранения резервной копии, "
        "проведения Code Review через Pull Request и запуска CI/CD.",
    )

    add_header(doc, "2.2. Стратегии ветвления: Git Flow, GitHub Flow, Trunk-Based Development", level=2)
    add_body_p(
        doc,
        "На практике применяются три основные стратегии управления ветками. Git Flow разделяет "
        "жизненный цикл на две долговременные ветки — стабильную main (только релизные версии) и "
        "интеграционную develop — дополняя их вспомогательными ветками feature/* (новая функциональность), "
        "release/* (предрелизная заморозка, документация и багфиксы) и hotfix/* (срочное исправление "
        "дефектов продакшна). Эта модель оптимальна для версионных продуктов с контролируемым циклом "
        "выпуска (v1.0.0, v1.1.0).",
    )
    add_body_p(
        doc,
        "GitHub Flow упрощает схему до одной постоянной ветки main, от которой под каждую задачу "
        "создаётся короткая ветка с последующим Pull Request, проверкой тестами и немедленным вливанием "
        "и деплоем в main. Trunk-Based Development (TBD) сводит ветвление к минимуму: разработчики "
        "интегрируют изменения в общий ствол (trunk/main) ежедневно мелкими порциями или короткими "
        "ветками, скрывая незавершённую функциональность под feature flags, что требует высокой зрелости "
        "автоматических тестов и непрерывного деплоя.",
    )

    add_header(doc, "2.3. Конфликты слияния и способы синхронизации веток", level=2)
    add_body_p(
        doc,
        "Конфликт слияния возникает в ситуации, когда две объединяемые ветки независимо изменили одни "
        "и те же строки одного файла (либо одна ветка удалила файл, а другая его модифицировала). Если "
        "правки затрагивают разные участки, Git объединяет их автоматически (алгоритм ort). При "
        "совпадении изменённых строк Git останавливает merge и вставляет служебные маркеры "
        "<<<<<<< HEAD, ======= и >>>>>>> <ветка>, требуя осознанного ручного выбора разработчика.",
    )
    add_body_p(
        doc,
        "Команда git fetch загружает новые коммиты и ветки с удалённого сервера, не изменяя текущую "
        "рабочую ветку; git pull объединяет fetch и последующее слияние (или rebase). Команда git merge "
        "объединяет ветки с сохранением исходных коммитов и топологии ветвления (особенно с флагом "
        "--no-ff), тогда как git rebase переносит коммиты текущей ветки поверх новой базы, делая "
        "историю линейной, но переписывая SHA-1 хэши (поэтому rebase нельзя применять на общих ветках). "
        "Чтобы не потерять изменения после ручного разрешения конфликта, обязательно удаляются все "
        "маркеры конфликта, проверяется целостность файла, запускаются тесты и выполняется финальный git commit.",
    )

    add_header(doc, "2.4. Управление релизами, SemVer, Git Tags и CHANGELOG", level=2)
    add_body_p(
        doc,
        "Релизом называется зафиксированная, полностью протестированная и задокументированная версия "
        "программного продукта, готовая к передаче пользователям. Для нумерации версий используется "
        "семантическое версионирование (SemVer) формата MAJOR.MINOR.PATCH: MAJOR увеличивается при "
        "обратно несовместимых изменениях (например, 1.0.0 — первый стабильный релиз TaskPulse), "
        "MINOR — при добавлении новой обратной совместимой функциональности (например, 1.1.0 при добавлении "
        "REST API маршрутов), PATCH — при исправлении ошибок без изменения API (1.1.1).",
    )
    add_body_p(
        doc,
        "Технически релиз закрепляется аннотированным тегом Git (git tag -a v1.0.0), который хранит "
        "имя автора, дату, сообщение и не сдвигается при дальнейших коммитах. Пользовательский контекст "
        "оформляется в CHANGELOG.md (разделы Added, Changed, Fixed в хронологическом порядке) и "
        "RELEASE_NOTES.md / GitHub Release (резюме релиза, архивы исходного кода и инструкции по запуску).",
    )


def build_day13_report():
    doc = docx.Document()
    for section in doc.sections:
        section.top_margin = Inches(0.79)
        section.bottom_margin = Inches(0.79)
        section.left_margin = Inches(1.18)
        section.right_margin = Inches(0.59)

    shots_dir = os.path.join(BASE_DIR, "docs", "testing", "screenshots")
    build_title_page(doc)

    # 1. Цель и задачи
    add_header(doc, "1. Цель и задачи работы", level=1)
    add_body_p(
        doc,
        "Цель тринадцатого дня производственной практики (07.12.2026) — освоить принципы управления "
        "версиями программного обеспечения и выбрать стратегию ветвления Git для проекта «TaskPulse», "
        "организовать изолированную разработку через ветки feature/* и release/*, отработать процесс "
        "Pull Request и Code Review, смоделировать и разрешить конфликт слияния вручную, подготовить "
        "CHANGELOG.md, выпустить стабильный релиз v1.0.0 на GitHub (с тегом v1.0.0) и настроить "
        "статическую публикацию через GitHub Pages.",
    )
    add_bullet_p(doc, "провести аудит текущего состояния Git-репозитория (ветки, коммиты, теги, remote);")
    add_bullet_p(doc, "сравнить стратегии ветвления, обосновать Git Flow и закрепить правила в docs/GIT_WORKFLOW.md;")
    add_bullet_p(doc, "реализовать функциональные изменения на отдельных ветках feature/* и провести слияние через Pull Request #2 с Code Review;")
    add_bullet_p(doc, "намеренно воспроизвести merge-конфликт в docs/RELEASE_NOTES.md и устранить его вручную;")
    add_bullet_p(doc, "выполнить предрелизную проверку качества, оформить CHANGELOG.md, выпустить тег v1.0.0, GitHub Release и публикацию на GitHub Pages.")

    # 2. Теория
    add_theory_section(doc)

    # 3. Задание 1. Анализ исходного состояния репозитория
    add_header(doc, "3. Анализ исходного состояния репозитория (Задание 1)", level=1)
    add_body_p(
        doc,
        "Перед реорганизацией ветвления был выполнен аудит локального и удалённого репозитория "
        "taskpulse-tracker командами git status, git branch -a, git log --oneline --graph --all, "
        "git remote -v и git tag. Результаты стартового среза сведены в таблицу ниже:",
    )
    baseline_rows = [
        ("Основная ветка и рабочий каталог", "main (fbd4456), working tree clean (незавершённых правок нет)"),
        ("Существующие ветки (на старт дня)", "main, fix/manual-testing, feature/automated-testing, refactor/code-quality, analysis/quality-metrics"),
        ("История и количество коммитов", "30 коммитов с понятной Conventional-историей от Дня 1 до Дня 12"),
        ("Удалённый репозиторий (origin)", "https://github.com/pahauniti/taskpulse-tracker.git (зеркало PAHAUNITI)"),
        ("Существующие релизы и теги", "git tag пуст (0 тегов), CHANGELOG.md и RELEASE_NOTES.md отсутствуют"),
        ("Вывод по состоянию проекта", "История линейна, однако отсутствует интеграционная ветка develop, регламент GIT_WORKFLOW.md и релизные артефакты v1.0.0"),
    ]
    render_styled_table(
        doc,
        ["Параметр аудита", "Зафиксированное состояние до начала работ"],
        baseline_rows,
        [2.3, 4.3],
    )

    # 4. Задание 2. Выбор стратегии ветвления
    add_header(doc, "4. Выбор стратегии ветвления и docs/GIT_WORKFLOW.md (Задание 2)", level=1)
    add_body_p(
        doc,
        "На основании требований к проекту «TaskPulse» (плановая команда 3–10 разработчиков, послойная "
        "архитектура Auth/Kanban/TimeTracking/CLI + будущий REST API, версионные релизы по SemVer и "
        "обязательный CI-контроль) был выбран Адаптированный Git Flow и закреплён в документе docs/GIT_WORKFLOW.md.",
    )
    strat_rows = [
        ("Основные ветки", "main + develop", "Только main", "Только main (trunk)"),
        ("Изоляция неготовых задач", "Высокая (develop буферизует фичи)", "Средняя (сразу в main)", "Низкая без feature flags"),
        ("Фаза стабилизации релиза", "Отдельная release/1.0.0", "Нет отдельной ветки", "Необязательна (CD)"),
        ("Порог дисциплины и автотестов", "Средний (явный PR и merge)", "Низкий", "Очень высокий (CD + toggles)"),
        ("Применимость для TaskPulse", "Оптимально (выбран)", "Подходит для микро-правок", "Избыточно (нет авто-CD)"),
    ]
    render_styled_table(
        doc,
        ["Критерий", "Git Flow (выбран)", "GitHub Flow", "Trunk-Based Dev"],
        strat_rows,
        [1.7, 1.75, 1.55, 1.6],
    )
    add_body_p(
        doc,
        "В docs/GIT_WORKFLOW.md зафиксированы: роли веток (main, develop, feature/<slug>, fix/<slug>, "
        "release/X.Y.Z, hotfix/X.Y.Z и orphan-ветка gh-pages для веб-витрины), формат именования "
        "(нижний регистр через дефис), префиксы Conventional Commits (feat:, fix:, refactor:, test:, "
        "docs:, ci:), обязательные локальные ворота перед PR (ruff check, pytest --cov-branch, --demo) "
        "и 6-шаговый регламент выпуска релиза SemVer.",
    )

    # 5. Задание 3. Организация веток
    add_header(doc, "5. Организация веток и реализация изменений (Задание 3)", level=1)
    add_body_p(
        doc,
        "От стабильного коммита main (fbd4456) создана интеграционная ветка develop, далее — "
        "функциональные ветки feature/burndown-cli-format и feature/cli-version-flag, две ветки "
        "учебного конфликта и финальная релизная ветка release/1.0.0. В функциональных ветках "
        "выполнены реальные доработки, закрывшие в том числе отложенную рекомендацию R-05 из Дня 12:",
    )
    branches_rows = [
        ("develop", "main (fbd4456)", "Интеграция фич, docs/GIT_WORKFLOW.md (66ac4af), обновление CI (.github/workflows/tests.yml, 336a0fb)", "Синхронизирована (1d8a7e2)"),
        ("feature/burndown-cli-format", "develop (66ac4af)", "Вынесена функция print_burndown_report() в src/main.py, переведён CLI-вывод 5.Burndown (R-05), добавлены assertions в tests/test_integration_day5.py (119b370)", "Влита в develop (f101cf3)"),
        ("feature/cli-version-flag", "develop (f101cf3)", "Добавлен CLI-аргумент --version через load_config() в src/main.py и автотест test_main_cli_version_flag (fd031dd)", "Влита через PR #2 (8205e14)"),
        ("release/1.0.0", "develop (8205e14)", "Подготовка CHANGELOG.md, финальных RELEASE_NOTES.md и актуализация README.md (70d415d)", "Влита в main и develop"),
        ("gh-pages (orphan)", "Независимый корень", "Публикация статического прототипа Web UI (13 файлов: index.html, styles/*, js/*, .nojekyll) (14f39db)", "Активна (Pages)"),
    ]
    render_styled_table(
        doc,
        ["Ветка", "База", "Реальные изменения и коммиты", "Итоговый статус"],
        branches_rows,
        [1.55, 1.15, 2.7, 1.2],
        highlight_col=3,
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "01_git_branches_log_day13.png"),
        "Рисунок 1 — Структура локальных и удалённых веток (git branch -a) и граф коммитов Git Flow",
        width_in=6.2,
    )

    # 6. Задание 4. Pull Request и Code Review
    add_header(doc, "6. Работа с Pull Request и проведение Code Review (Задание 4)", level=1)
    add_body_p(
        doc,
        "Для интеграции функциональной ветки feature/cli-version-flag (коммит fd031dd) в базовую ветку "
        "develop на GitHub был оформлен и доработан Pull Request #2 (feat(cli): add --version release "
        "flag). Первоначально при создании PR через веб-интерфейс в качестве базы ошибочно подставилась "
        "ветка main (а также были случайно открыты черновики PR #1 и PR #3). В рамках дисциплины Git "
        "Flow дубли #1 и #3 были корректно закрыты без слияния, а у PR #2 изменена базовая ветка на develop.",
    )
    add_body_p(
        doc,
        "Описание PR #2 включало все обязательные разделы: цель изменений (быстрая диагностика версии и "
        "окружения перед релизом), список файлов (src/main.py, tests/test_integration_day5.py), сводку "
        "проверок (ruff check src/ tests/ config/ — All checks passed!, pytest -q — 78 passed, ручной "
        "вывод TaskPulse v1.0.0 (development) с кодом 0) и оценку минимальных рисков. Далее автор "
        "выполнил самостоятельное Code Review в комментариях (проверка изоляции ветки --version до "
        "запуска меню, освобождения ресурсов в finally: close_logging(), чтения версии из SSOT load_config() "
        "и наличия автотеста), после чего PR #2 был объединён коммитом 8205e14.",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "04_github_pr_merged_day13.png"),
        "Рисунок 2 — Объединённый Pull Request #2 на GitHub со статусом Merged, комментарием Code Review и коммитом 8205e14",
        width_in=6.2,
    )

    # 7. Задание 5. Учебный конфликт слияния
    add_header(doc, "7. Моделирование и ручное разрешение конфликта слияния (Задание 5)", level=1)
    add_body_p(
        doc,
        "Для практической отработки разрешения конфликтов от черновика docs/RELEASE_NOTES.md на ветке "
        "develop (коммит b25803b, строка 1: «# TaskPulse Release Notes Draft») были созданы две ветки: "
        "conflict/header-cli (142ff9b) с заголовком «# TaskPulse v1.0.0 — CLI Kanban & Burndown Engine» и "
        "conflict/header-platform (56b1aa8) с заголовком «# TaskPulse v1.0.0 — Issue Tracker & Analytics "
        "Platform». После слияния первой ветки в develop (a4bc067) попытка git merge conflict/header-platform "
        "привела к ожидаемому конфликту: CONFLICT (content): Merge conflict in docs/RELEASE_NOTES.md.",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "02_git_conflict_before_day13.png"),
        "Рисунок 3 — Вывод git merge / git status и исходные маркеры конфликта в docs/RELEASE_NOTES.md",
        width_in=6.2,
    )
    add_callout(
        doc,
        "Причина конфликта: обе ветки одновременно модифицировали первую строку одного файла, поэтому "
        "Git не смог выбрать верный вариант автоматически.\n"
        "Принятое решение: ручным редактированием обе формулировки объединены в единый точный заголовок "
        "«# TaskPulse v1.0.0 — Issue Tracker, CLI Kanban & Burndown Analytics», отражающий одновременно "
        "доменную роль (Issue Tracker / Kanban) и аналитический модуль (Burndown). После проверки "
        "отсутствия маркеров <<<<<<<, =======, >>>>>>> конфликт зафиксирован коммитом b4ea9e8.",
        title="Анализ и обоснование разрешения конфликта",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "03_git_conflict_resolved_day13.png"),
        "Рисунок 4 — Итоговое содержимое docs/RELEASE_NOTES.md без маркеров и граф коммитов после merge (b4ea9e8)",
        width_in=6.2,
    )

    # 8. Задания 6 и 7. Подготовка релиза v1.0.0, CHANGELOG и Git Tag
    add_header(doc, "8. Подготовка стабильного релиза v1.0.0 и создание Git Tag (Задания 6–7)", level=1)
    add_body_p(
        doc,
        "На релизной ветке release/1.0.0 выполнен полный предрелизный контроль готовности, сформированы "
        "файлы CHANGELOG.md (по стандарту Keep a Changelog, версия [1.0.0] - 2026-12-07 с разделами "
        "Added, Changed, Fixed) и docs/RELEASE_NOTES.md, а также актуализирован README.md (бейджи "
        "Release v1.0.0 и GitHub Pages, таблица метрик 78/78, команда --version, хронология Дни 1–13).",
    )
    release_checks = [
        ("Статический анализ (Ruff)", "ruff check . и ruff check src/ tests/ config/", "All checks passed (0 предупреждений и ошибок)", "Выполнено"),
        ("Набор автотестов (Pytest + Cov)", "pytest -v --cov=src --cov-branch --cov-report=term-missing", "78 passed за 8.91 с; покрытие 96.0% (928 stmts, 158 branches)", "Выполнено"),
        ("Работа основных функций CLI", "python -m src.main --version и --demo", "Вывод v1.0.0 (development), все 5 E2E сценариев + Burndown PASSED", "Выполнено"),
        ("Проверка секретов и мусора", "git status -s и поиск tracked .env / *.log / *.db", "Рабочее дерево чисто; в индексе только безопасный config/.env.example", "Выполнено"),
        ("Облачный CI (GitHub Actions)", "Автопрогоны Automated Tests #13 (main), #14 (release), #15 (develop)", "Все 3 пайплайна завершились успешно (Passed за 19–30 с)", "Выполнено"),
    ]
    render_styled_table(
        doc,
        ["Пункт чек-листа релиза", "Команда / источник проверки", "Фактический результат", "Статус"],
        release_checks,
        [1.55, 1.9, 2.25, 0.9],
        highlight_col=3,
    )
    add_body_p(
        doc,
        "После слияния release/1.0.0 (70d415d) в main (merge-коммит cdc513a) и обратной синхронизации в "
        "develop (1d8a7e2) на целевом коммите main создан аннотированный тег командой git tag -a v1.0.0 "
        "-m \"Release version 1.0.0\" и выполнен push всех веток и тега (git push origin main develop "
        "release/1.0.0 v1.0.0). На рисунке 5 зафиксирован прогон предрелизных проверок и вывод git show v1.0.0.",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "05_release_checks_tag_day13.png"),
        "Рисунок 5 — Финальные проверки на ветке main (Ruff 0, Pytest 78 passed, --version) и метаданные тега v1.0.0",
        width_in=6.2,
    )

    # 9. Задания 8 и 9. GitHub Release и GitHub Pages
    add_header(doc, "9. Публикация GitHub Release v1.0.0 и GitHub Pages (Задания 8–9)", level=1)
    add_body_p(
        doc,
        "На основе отправленного тега v1.0.0 (коммит cdc513a) в разделе Releases репозитория создан и "
        "опубликован официальный релиз «TaskPulse v1.0.0 — Issue Tracker, Kanban & Burndown Analytics» с "
        "меткой Latest, подробным описанием возможностей и автоматически сгенерированными архивами "
        "Source code (zip) и Source code (tar.gz). Поскольку TaskPulse представляет собой "
        "Python-пакет и CLI-инструмент, отдельная бинарная сборка (.exe) не требовалась.",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "07_github_release_day13.png"),
        "Рисунок 6 — Опубликованный официальный релиз v1.0.0 со статусом Latest на GitHub",
        width_in=6.2,
    )
    add_body_p(
        doc,
        "Оценка применимости GitHub Pages (Задание 9): основное backend-ядро TaskPulse (src/) написано "
        "на Python 3.12 (криптография PBKDF2-HMAC-SHA256, логирование RotatingFileHandler/application.log, "
        "управление переменными .env и планируемый API FastAPI), поэтому оно не может выполняться на "
        "статическом хостинге GitHub Pages без отдельного сервера приложений (VPS или Docker-контейнера). "
        "Для полноценного использования Python-ядра в docs/RELEASE_NOTES.md и README.md приведена "
        "подробная пошаговая инструкция локального запуска.",
    )
    add_body_p(
        doc,
        "Одновременно с этим подготовленный для демонстрации интерфейса автономный статический "
        "прототип Web UI (HTML5 + CSS3 + модульный JavaScript с relative-путями ./styles/* и ./js/*, "
        "сохранение состояния в localStorage) был размещён на изолированной orphan-ветке gh-pages "
        "(коммит 14f39db с маркером .nojekyll) и опубликован по адресу "
        "https://pahauniti.github.io/taskpulse-tracker/. Проверка в браузере подтвердила код ответа "
        "HTTP 200 и корректную работу всех 4 вкладок (Доска Kanban, Бэклог, Аналитика спринта, Настройки и аудит).",
    )
    add_image_box(
        doc,
        os.path.join(shots_dir, "06_github_pages_live_day13.png"),
        "Рисунок 7 — Опубликованный статический веб-прототип TaskPulse на GitHub Pages (HTTP 200)",
        width_in=6.2,
    )

    # 10. Обязательные команды Git из раздела 6 методики
    add_header(doc, "10. Освоенные практические команды Git (сводный справочник)", level=1)
    git_cmds_rows = [
        ("git branch", "Просмотр, создание и удаление веток (-a, -d)", "Аудит всех локальных/remote веток; проверка наличия main, develop, feature/*, release/1.0.0"),
        ("git checkout", "Переключение веток/файлов или создание ветки (-b)", "Создание feature/burndown-cli-format от develop на этапе разработки (аналог switch -c)"),
        ("git switch", "Современная команда безопасного переключения веток (-c)", "Создание develop, feature/cli-version-flag, conflict/*, release/1.0.0 и переходы между ними"),
        ("git merge", "Объединение истории другой ветки (--no-ff)", "Вливание feature/burndown-cli-format, конфликт conflict/header-platform и синхронизация release/1.0.0"),
        ("git fetch", "Загрузка изменений с remote без модификации HEAD", "Проверка новых коммитов PR #2 в origin/develop до локального слияния"),
        ("git pull", "Скачивание изменений и обновление текущей ветки (--ff-only)", "Подтягивание merge-коммита PR #2 (8205e14) с GitHub в локальный develop"),
        ("git push", "Отправка локальных коммитов, веток и тегов в origin (-u)", "Публикация develop, feature/*, orphan gh-pages, release/1.0.0 и тега v1.0.0"),
        ("git log", "Просмотр графа и истории коммитов (--oneline --graph --all)", "Визуализация топологии слияний, PR #2 и ветвей конфликта до/после разрешения"),
        ("git tag", "Создание аннотированных релизных меток (-a) и просмотр (git show)", "Фиксация стабильного релиза git tag -a v1.0.0 на коммите cdc513a ветки main"),
    ]
    render_styled_table(
        doc,
        ["Команда Git", "Назначение", "Практическое применение в проекте TaskPulse"],
        git_cmds_rows,
        [1.15, 2.25, 3.2],
    )

    # 11. Контрольные вопросы (1-12)
    add_header(doc, "11. Ответы на контрольные вопросы", level=1)
    qa_list = [
        (
            "1. Для чего необходима система контроля версий?",
            "Для хронологического сохранения всех версий исходного кода, безопасного отката к рабочим "
            "состояниям, отслеживания авторства и причин каждого изменения, а также организации "
            "параллельной командной разработки без потери и перезаписи правок.",
        ),
        (
            "2. Чем Git отличается от GitHub?",
            "Git — это локальная распределённая система контроля версий (утилита командной строки), "
            "которая хранит историю и управляет ветками на диске разработчика. GitHub — это облачный "
            "веб-сервис хостинга Git-репозиториев с инструментами командного взаимодействия: Pull Request, "
            "Code Review, Issues, Releases, GitHub Actions CI и GitHub Pages.",
        ),
        (
            "3. Что такое ветка в Git?",
            "Ветка (branch) — это лёгкий подвижный указатель на конкретный коммит. Она позволяет "
            "изолировать разработку новой функциональности (как feature/cli-version-flag) или "
            "подготовку релиза (release/1.0.0) от стабильного кода основной ветки main.",
        ),
        (
            "4. В чём разница между Git Flow и GitHub Flow?",
            "В Git Flow поддерживаются две долгоживущие ветки (main и develop) плюс специализированные "
            "ветки feature/*, release/* и hotfix/* — модель ориентирована на плановые версионные релизы. "
            "В GitHub Flow используется одна основная ветка main: каждая задача делается в короткой "
            "ветке, проходит Pull Request и сразу вливается в main.",
        ),
        (
            "5. Что такое Pull Request?",
            "Pull Request (запрос на слияние) — это формальное предложение интегрировать изменения из "
            "одной ветки (например, feature/cli-version-flag) в целевую ветку (develop) на платформе "
            "GitHub, позволяющее просмотреть diff, прогнать CI-тесты и провести Code Review до merge.",
        ),
        (
            "6. Почему возникают конфликты слияния?",
            "Конфликты возникают, когда две объединяемые ветки внесли несовместимые правки в одни и "
            "те же строки файла (или одна ветка изменила файл, а другая его удалила), и Git не может "
            "определить приоритетный вариант автоматически.",
        ),
        (
            "7. Чем Merge отличается от Rebase?",
            "Merge объединяет две ветки с сохранением реальной истории и при --no-ff создаёт явный "
            "merge-коммит с двумя родителями. Rebase переносит коммиты одной ветки поверх последнего "
            "коммита другой, делая историю линейной ценой перезаписи SHA-1 хэшей.",
        ),
        (
            "8. Что такое семантическое версионирование?",
            "SemVer (Semantic Versioning) — стандарт нумерации релизов в формате MAJOR.MINOR.PATCH: "
            "MAJOR повышается при несовместимых изменениях (1.0.0 -> 2.0.0), MINOR — при новой "
            "совместимой функциональности (1.1.0), PATCH — при обратно совместимых исправлениях (1.1.1).",
        ),
        (
            "9. Для чего используется Git Tag?",
            "Git Tag закрепляет постоянное человекочитаемое имя (например, v1.0.0) за неизменяемым "
            "коммитом в истории. В отличие от ветки, тег не сдвигается при последующих коммитах и "
            "служит точкой привязки для релизов и откатов.",
        ),
        (
            "10. Что должно содержаться в CHANGELOG?",
            "Хронологический перечень значимых для пользователей и разработчиков изменений по каждой "
            "версии, сгруппированный по категориям Added (новая функциональность), Changed (улучшения и "
            "изменения поведения) и Fixed (исправленные дефекты).",
        ),
        (
            "11. Чем GitHub Release отличается от обычного коммита?",
            "Обычный коммит фиксирует внутреннее техническое состояние файлов в ветке. GitHub Release "
            "привязывается к релизному тегу (v1.0.0), публикуется в витрине Releases со структурированными "
            "Release Notes, статусом Latest и готовыми архивами/артефактами сборки для конечных пользователей.",
        ),
        (
            "12. Почему GitHub Pages не подходит для размещения серверных приложений?",
            "GitHub Pages раздаёт только статические ресурсы (HTML, CSS, JS, изображения) и не запускает "
            "серверный runtime (Python, PHP, Node.js, БД), поэтому backend-логика TaskPulse запускается "
            "локально или на сервере приложений, а на GitHub Pages размещён только автономный статический прототип Web UI.",
        ),
    ]
    for q_text, a_text in qa_list:
        add_body_p(doc, q_text, bold_prefix="Вопрос: ", indent=False)
        add_body_p(doc, a_text, bold_prefix="Ответ: ", indent=True)

    # 12. Итоговые выводы
    add_header(doc, "12. Итоговые выводы", level=1)
    add_body_p(
        doc,
        "В ходе тринадцатого дня производственной практики программный проект «TaskPulse» переведён "
        "на промышленный процесс управления версиями по модели Адаптированного Git Flow (docs/GIT_WORKFLOW.md). "
        "На отдельных ветках develop, feature/burndown-cli-format и feature/cli-version-flag реализованы "
        "форматирование Burndown-отчёта (R-05) и диагностический флаг --version, проведённый через полный "
        "цикл Pull Request #2 с Code Review и слиянием (8205e14). Практически отработано моделирование и "
        "ручное разрешение конфликта слияния в docs/RELEASE_NOTES.md (b4ea9e8).",
    )
    add_body_p(
        doc,
        "Итоговая сборка стабилизирована на ветке release/1.0.0, прошла полную предрелизную проверку "
        "(Ruff 0 ошибок, Pytest 78/78 passed, покрытие ветвлений 96.0%, зелёные пайплайны GitHub Actions), "
        "влита в main и develop, закреплена аннотированным тегом v1.0.0 и опубликована в виде официального "
        "GitHub Release. Дополнительно на orphan-ветке gh-pages развёрнут статический интерактивный прототип "
        "Web UI на GitHub Pages с честным документированием ограничений серверной среды.",
    )

    report_dir = os.path.join(BASE_DIR, "docs", "reports")
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "day-13-report.docx")
    doc.save(report_path)
    print(f"[+] Отчет Дня 13 сохранен: {report_path}")

    desktop_dirs = [r"C:\Users\paha2\Desktop", r"C:\Users\paha2\OneDrive\Desktop"]
    out_name = "Отчет_Практика_День13_Коновалов_ИСП431.docx"
    for d in desktop_dirs:
        if os.path.exists(d):
            dest = os.path.join(d, out_name)
            shutil.copy2(report_path, dest)
            print(f"[+] Скопировано на Рабочий стол: {dest}")

    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    print("[+] Кэш проводника обновлен (SHChangeNotify).")
    return report_path


if __name__ == "__main__":
    build_day13_report()
