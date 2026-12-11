<div align="center">

<img src="docs/assets/taskpulse-hero.png" alt="TaskPulse Banner" width="100%" />

<h3>Легковесная система контроля, планирования задач и аналитики спринтов (Issue Tracker &amp; Kanban)</h3>

<p>
  Производственная практика по специальности <strong>09.02.07</strong> (группа ИСП 431) ·
  Автор: <strong>Коновалов П. С.</strong> · Руководитель: <strong>Роман Владимирович</strong>
</p>

<p>
  <a href="https://github.com/PAHAUNITI/taskpulse-tracker/releases/tag/v1.0.0">
    <img src="https://img.shields.io/badge/Release-v1.0.0-18181B?style=flat-square&logo=github&logoColor=E4E4E7" alt="Release v1.0.0" />
  </a>
  <a href="https://github.com/PAHAUNITI/taskpulse-tracker/actions/workflows/tests.yml">
    <img src="https://github.com/PAHAUNITI/taskpulse-tracker/actions/workflows/tests.yml/badge.svg?style=flat-square" alt="GitHub Actions CI" />
  </a>
  <a href="https://pahauniti.github.io/taskpulse-tracker/">
    <img src="https://img.shields.io/badge/GitHub%20Pages-Web%20UI%20Demo-27272A?style=flat-square&logo=githubpages&logoColor=E4E4E7" alt="GitHub Pages Web UI" />
  </a>
  <a href="pyproject.toml">
    <img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12-27272A?style=flat-square&logo=python&logoColor=E4E4E7" alt="Python 3.12" />
  </a>
  <a href="docs/testing/UNIT_TEST_REPORT.md">
    <img src="https://img.shields.io/badge/Tests-89%20Passed-27272A?style=flat-square&logo=pytest&logoColor=E4E4E7" alt="89 Passed" />
  </a>
  <a href="docs/metrics/QUALITY_ASSESSMENT.md">
    <img src="https://img.shields.io/badge/Coverage-88.6%25%20Branches-27272A?style=flat-square" alt="Coverage 88.6%" />
  </a>
  <a href="pyproject.toml">
    <img src="https://img.shields.io/badge/Ruff-0%20Errors-27272A?style=flat-square&logo=ruff&logoColor=E4E4E7" alt="Ruff 0 Errors" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-18181B?style=flat-square" alt="MIT License" />
  </a>
</p>

<p>
  <a href="#о-проекте">О проекте</a> ·
  <a href="docs/USER_GUIDE.md">Руководство пользователя</a> ·
  <a href="docs/INSTALLATION_GUIDE.md">Установка</a> ·
  <a href="docs/TROUBLESHOOTING.md">Устранение ошибок</a> ·
  <a href="#быстрый-старт">Быстрый старт</a> ·
  <a href="#навигация-по-документации">Документация</a>
</p>

</div>

---

## О проекте

**TaskPulse** — это модульный трекер задач и Kanban-доска, спроектированный по принципам **Clean Architecture** и **Contract-First** как компактная альтернатива перегруженным корпоративным ALM-системам для команд из 3–10 разработчиков.

Ключевые возможности:
- **Контроль потока Kanban и WIP-лимитов** с валидацией допустимых переходов между статусами (`BACKLOG` → `TODO` → `IN_PROGRESS` → `CODE_REVIEW` → `DONE`).
- **Защита доступа и аутентификация:** хэширование паролей `PBKDF2-HMAC-SHA256` (`100 000` итераций), безопасная сверка `secrets.compare_digest`, сессионные токены с TTL и 4-ролевая модель RBAC.
- **Командная веб-платформа и изоляция сессий:** самостоятельная регистрация и вход пользователей (первый аккаунт в `--no-seed` получает `ADMINISTRATOR`, остальные — `DEVELOPER`), хранение сессий браузеров в `SQLiteStorage` (`web_sessions`), управление ролями и изолированные личные заметки (`personal_notes`).
- **Спринты, обсуждения и файловые вложения:** создание и активация спринтов (`sprints`), захват задач в работу (`Взять себе`), комментарии к тикетам (`task_comments`), безопасная загрузка и скачивание файлов (`task_attachments`) с проверкой расширений и лимита размера.
- **Коммуникация в реальном времени (WebSocket `/ws`):** общий канал команды (`#general`), приватные личные диалоги 1-на-1 (`dm:<u1>:<u2>` с защитой от IDOR) и live-индикатор онлайн-участников.
- **Учёт трудозатрат и Burndown:** списание времени (`Worklog`), пересчёт остатка оценки и расчёт закрытия скоупа выбранного спринта.
- **Безопасное логирование и валидация:** строгая доменная иерархия `DomainError`, защита от `NaN`/`Inf`/`bool`/`ReDoS`, маскирование секретов в `application.log`.

| Роль RBAC | Ключевые права и ограничения |
| :--- | :--- |
| **Administrator** | Управление пользователями, проектами, конфигурацией WIP-лимитов и аудитом |
| **Team Lead** | Назначение исполнителей, управление приоритетами, настройка WIP и Burndown-аналитика |
| **Developer** | Создание задач, движение карточек по Kanban-доске, списание рабочего времени |
| **Observer** | Режим «только чтение»: просмотр доски и метрик без права модификации сущностей |

---

## Качество в цифрах

Показатели сняты инструментом [`scripts/metrics/collect_quality_metrics.py`](scripts/metrics/collect_quality_metrics.py) и зафиксированы в [`docs/metrics/QUALITY_ASSESSMENT.md`](docs/metrics/QUALITY_ASSESSMENT.md):

| Код и архитектура | Надёжность и тесты | Производительность | Эргономика CLI (UX) |
| :--- | :--- | :--- | :--- |
| **LOC:** `1 634` (`src/` + `config/`, аудит v1.0) | **Pass Rate:** `100%` (`78 / 78`) | **100 задач + доска:** `8.42 мс` | **UX-02 перевод:** `3` шага (`-25%`) |
| **CLOC:** `196` (`12.0%` докум.) | **Coverage:** `96.0%` (`Branches`) | **200 ворклогов + Burndown:** `20.37 мс` | **UX-03 время + отчёт:** `4` шага (`-20%`) |
| **Средняя длина $L_{avg}$:** `15.49` стр. | **DRE:** `100.0%` (`9 / 9` багов) | **Auth (PBKDF2):** `~198–226 мс` | **Среднее шагов:** `3.67` (`-15.2%`) |
| **Макс. сложность $V_{AST}(G)$:** `6` (`avg 2.28`) | **Ruff CI Gate:** `0 errors` | **Пик RAM (`tracemalloc`):** `~125 KB` | Подсказки ключей и переходов |

---

## Архитектура системы

Подсистемы изолированы в вертикальные модули, общаются через строгие иммутабельные `@dataclass(frozen=True)` контракты и объединены единым фасадом с внедрением зависимостей (`TaskPulseApp`). В режиме `--web` поверх того же ядра запускается FastAPI REST API + встроенный Web UI с постоянным хранением в `SQLiteStorage`:

```mermaid
flowchart LR
    WEB["Web UI + FastAPI API<br/>(src/server/)"] --> APP["Facade & DI Container<br/>(src/app.py · TaskPulseApp)"]
    CLI["CLI & E2E Demo<br/>(src/main.py)"] --> APP
    APP --> AUTH["Auth & RBAC<br/>(modules/auth)"]
    APP --> TASKS["Kanban & WIP<br/>(modules/tasks)"]
    APP --> TIME["Time & Burndown<br/>(modules/time_tracking)"]
    AUTH & TASKS & TIME --> DOMAIN["Domain Contracts & Validators<br/>(src/domain · frozen dataclasses)"]
    APP & AUTH & TASKS & TIME --> DB["SQLiteStorage & Seed<br/>(src/infrastructure/database.py)"]
    APP & CLI --> INFRA["Logger + SensitiveDataFilter<br/>& AppConfig (config/)"]
```

| Слой / Модуль | Назначение | Покрытие |
| :--- | :--- | :---: |
| [`src/app.py`](src/app.py) | Фасад `TaskPulseApp`, управление сессиями и DI-связывание сервисов | `97.5%` |
| [`src/domain/`](src/domain/contracts.py) | Иммутабельные сущности, переходы Kanban, 9 классов `DomainError`, валидаторы | `98.3%–100%` |
| [`src/modules/auth/`](src/modules/auth/service.py) | Регистрация, `PBKDF2-HMAC-SHA256`, проверка email без ReDoS, сессии | `98.8%–100%` |
| [`src/modules/tasks/`](src/modules/tasks/service.py) | Создание тикетов (`TP-XXX`), однопроходная фильтрация, контроль WIP | `97.0%–100%` |
| [`src/modules/time_tracking/`](src/modules/time_tracking/service.py) | Учёт `Worklog` и расчёт Burndown-отчёта спринта | `97.0%–100%` |
| [`src/infrastructure/`](src/infrastructure/database.py) | Потокобезопасная БД `SQLiteStorage`, `CollabStore` (спринты/чаты/файлы), `seed.py` и `SensitiveDataFilter` | `SQLite + DI` |
| [`src/server/`](src/server/app.py) | FastAPI-приложение (REST API + WebSocket `/ws` через `RealtimeHub`), Pydantic DTO и встроенный Web UI | `Web + WS` |
| [`src/main.py`](src/main.py) | Единая точка входа (`--version`, `--demo`, `--interactive`, `--web`, `--no-seed`, `--db`) | `CLI / Server` |

---

## Технологический стек и системные требования

- **Текущая версия продукта:** **`v1.0.0`** (тег [`v1.0.0`](https://github.com/PAHAUNITI/taskpulse-tracker/releases/tag/v1.0.0) + Full-Stack Web & SQLite на `main`).
- **Операционная система:** Windows 10/11 (x64), Linux (Ubuntu 22.04+, Debian 12+), macOS 13+.
- **Базовое ПО:** Python **`>= 3.11`** (проверено на `3.12.10`), Git `>= 2.30`, `pip` и `venv`.
- **Аппаратные требования:** 64-битный CPU, от 512 МБ RAM, от 150 МБ свободного места на диске.
- **Стек технологий:** стандартная библиотека Python (включая `sqlite3`), **FastAPI** (`>= 0.115.0`) + **Uvicorn** (`>= 0.30.0`), `python-multipart` (`>= 0.0.12`), `httpx` (`>= 0.28.0`), `pytest` (`>= 9.0.0`), `pytest-cov` (`>= 7.0.0`), `ruff` (`>= 0.15.0`), HTML5/CSS3/JS Web UI, Docker + Nginx.

---

## Быстрый старт

> Подробная инструкция по локальной установке приведена в [`docs/INSTALLATION_GUIDE.md`](docs/INSTALLATION_GUIDE.md), по развёртыванию на **Linux VPS (Docker Compose / systemd + Nginx)** — в [`docs/DEPLOY_LINUX.md`](docs/DEPLOY_LINUX.md), а руководство пользователя — в [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md).

```bash
# 1. Клонирование и установка зависимостей (runtime Web/SQLite или полный dev-стек)
git clone https://github.com/PAHAUNITI/taskpulse-tracker.git
cd taskpulse-tracker
pip install -r requirements-dev.txt   # или pip install -r requirements.txt

# 2. Проверка версии релиза и активной конфигурации
python -m src.main --version

# 3. Запуск Full-Stack веб-приложения (демо-сид или чистая командная БД --no-seed)
python -m src.main --web
python -m src.main --web --host 0.0.0.0 --port 8000 --no-seed

# 4. Запуск в контейнере (Linux VPS)
docker compose up -d --build

# 4. Интерактивное консольное меню (в памяти или с общей БД SQLite)
python -m src.main --interactive
python -m src.main --interactive --db

# 5. Автоматический сквозной прогон 5 интеграционных сценариев (--demo) и CI Gate
python -m src.main --demo
ruff check src/ tests/ config/
pytest -v --cov=src --cov-branch --cov-report=term-missing
```

> **Демо в браузере (GitHub Pages):** статический интерактивный прототип Web UI доступен на [https://pahauniti.github.io/taskpulse-tracker/](https://pahauniti.github.io/taskpulse-tracker/) (работает автономно на `localStorage`). Для полноценной работы с REST API и постоянной БД SQLite запускайте `python -m src.main --web` локально.

---

## Визуальная галерея

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/testing/screenshots/01_app_running_demo.png" alt="Demo E2E Run" /><br/>
      <sub><b>1. E2E-демонстрация (5 сценариев ядра и Burndown)</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/testing/screenshots/02_pytest_coverage_metrics_day12.png" alt="Pytest Coverage & Ruff" /><br/>
      <sub><b>2. Автотесты (77 passed), покрытие 96.0% и Ruff 0 errors</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/testing/screenshots/03_perf_benchmark_table_day12.png" alt="Performance Benchmarks" /><br/>
      <sub><b>3. Бенчмарк операций (5 прогонов) и профилирование RAM</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/testing/screenshots/05_quality_improvements_summary_day12.png" alt="Quality Before/After" /><br/>
      <sub><b>4. Сводный эффект улучшений качества (R-01..R-03)</b></sub>
    </td>
  </tr>
</table>

<details>
<summary><b>Ещё скриншоты и архитектурные диаграммы (CLI UX, GitHub Actions, UML / IDEF0 / DFD)</b></summary>
<br/>

| UX-сравнение CLI «До / После» | Зелёный пайплайн GitHub Actions CI |
| :---: | :---: |
| <img src="docs/testing/screenshots/04_ux_cli_before_vs_after_day12.png" alt="UX CLI Comparison" /> | <img src="docs/testing/screenshots/06_github_actions_green_day10.png" alt="GitHub Actions CI" /> |

| Диаграмма классов UML | Диаграмма состояний Kanban | Потоки данных DFD Level 0 |
| :---: | :---: | :---: |
| <img src="docs/diagrams/class.png" alt="UML Class" /> | <img src="docs/diagrams/state-machine.png" alt="State Machine" /> | <img src="docs/diagrams/dfd-level-0.png" alt="DFD 0" /> |

</details>

---

## Навигация по документации

| Раздел | Ключевые документы |
| :--- | :--- |
| **Пользовательская и техническая документация** | [`USER_GUIDE.md`](docs/USER_GUIDE.md) · [`INSTALLATION_GUIDE.md`](docs/INSTALLATION_GUIDE.md) · [`DEPLOY_LINUX.md`](docs/DEPLOY_LINUX.md) · [`TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md) |
| **Релиз v1.0.0 и Git Flow (День 13)** | [`CHANGELOG.md`](CHANGELOG.md) · [`RELEASE_NOTES.md`](docs/RELEASE_NOTES.md) · [`GIT_WORKFLOW.md`](docs/GIT_WORKFLOW.md) · [Тег `v1.0.0`](https://github.com/PAHAUNITI/taskpulse-tracker/releases/tag/v1.0.0) |
| **Стандарты и Code Review** | [`CODING_STANDARDS.md`](docs/CODING_STANDARDS.md) · [`CODE_REVIEW_CHECKLIST.md`](docs/CODE_REVIEW_CHECKLIST.md) · [`CODE_REVIEW_REPORT.md`](docs/CODE_REVIEW_REPORT.md) · [`REFACTORING_REPORT.md`](docs/REFACTORING_REPORT.md) |
| **Тестирование и CI** | [`TEST_STRATEGY.md`](docs/testing/TEST_STRATEGY.md) · [`TEST_CASES.md`](docs/testing/TEST_CASES.md) · [`BUG_REPORTS.md`](docs/testing/BUG_REPORTS.md) · [`UNIT_TEST_REPORT.md`](docs/testing/UNIT_TEST_REPORT.md) · [`COVERAGE_REPORT.md`](docs/testing/COVERAGE_REPORT.md) |
| **Метрики качества (День 12)** | [`METRICS_PLAN.md`](docs/metrics/METRICS_PLAN.md) · [`CODE_METRICS.md`](docs/metrics/CODE_METRICS.md) · [`PERFORMANCE_REPORT.md`](docs/metrics/PERFORMANCE_REPORT.md) · [`UX_REPORT.md`](docs/metrics/UX_REPORT.md) · [`QUALITY_ASSESSMENT.md`](docs/metrics/QUALITY_ASSESSMENT.md) |
| **Требования и отчёты** | [`functional.md`](docs/requirements/functional.md) · [`non-functional.md`](docs/requirements/non-functional.md) · Каталог ГОСТ-отчётов [`docs/reports/`](docs/reports/) |

<details>
<summary><b>Полная структура репозитория</b></summary>

```text
taskpulse-tracker/
├── .github/
│   ├── ISSUE_TEMPLATE/                    # Формы Issue для баг-репортов и улучшений
│   ├── PULL_REQUEST_TEMPLATE.md           # Чек-лист проверки перед Pull Request
│   └── workflows/tests.yml                # GitHub Actions CI: ruff check + pytest --cov-branch
├── config/
│   ├── .env.example                       # Шаблон переменных окружения
│   └── settings.py                        # Загрузка конфигурации AppConfig и LOG_FILE
├── deploy/                                # Конфигурации Nginx (/ws + TLS) и systemd для Linux VPS
├── docs/
│   ├── assets/                            # Фирменный Hero-баннер и Social Preview PNG
│   ├── diagrams/                          # 10+ архитектурных диаграмм UML, IDEF0 и DFD
│   ├── metrics/                           # Отчёты и JSON-снимки (data/) метрик качества (День 12)
│   ├── DEPLOY_LINUX.md                    # Инструкция по деплою на Linux-сервер (Docker Compose / systemd)
│   ├── GIT_WORKFLOW.md                    # Стратегия ветвления (Adapted Git Flow) и правила PR
│   ├── INSTALLATION_GUIDE.md              # Инструкция по установке, настройке .env и проверке
│   ├── RELEASE_NOTES.md                   # Заметки к релизу v1.0.0 и локальный запуск
│   ├── TROUBLESHOOTING.md                 # Справочник типовых ошибок и способов устранения
│   ├── USER_GUIDE.md                      # Руководство пользователя с ЦА и сценариями CLI
│   ├── reports/                           # Официальные ГОСТ-отчёты .docx (Дни 1–15)
│   ├── requirements/                      # Спецификации FR-01..FR-12 и NFR-01..NFR-10
│   └── testing/                           # Документация ручного, unit-тестирования и скриншоты
├── presentation/                          # Материалы защиты (PPTX/PDF, Speech.docx, Defense_Questions.docx)
├── scripts/
│   ├── metrics/                           # Сборщик метрик качества (collect_quality_metrics.py)
│   ├── reports/                           # Генераторы ГОСТ Word-отчётов (day_01..day_15_report.py)
│   └── visuals/                           # Генераторы диаграмм, скриншотов и баннеров GitHub
├── src/
│   ├── app.py                             # Фасад приложения и DI-контейнер (TaskPulseApp)
│   ├── main.py                            # Единая точка входа (--version, --demo, --interactive, --web, --db)
│   ├── domain/                            # Контракты, исключения DomainError и валидаторы
│   ├── infrastructure/                    # SQLiteStorage, CollabStore (спринты/чаты/файлы), seed.py и SensitiveDataFilter
│   ├── modules/                           # Изолированные модули auth, tasks и time_tracking
│   ├── client/types/index.ts              # Каркас клиентских типов TypeScript
│   └── server/                            # FastAPI REST + WebSocket (api/, realtime.py, app.py) и Web UI (web/)
├── tests/                                 # 89 автотестов (unit + интеграция + SQLite + REST + WebSocket)
├── CHANGELOG.md                           # История изменений релиза (Keep a Changelog / SemVer)
├── CONTRIBUTING.md                        # Правила разработки и верификации PR
├── Dockerfile                             # Rootless-контейнер Python 3.12 для продакшен-запуска
├── docker-compose.yml                     # Docker Compose стек с постоянным томом ./data
├── LICENSE                                # Лицензия MIT
├── pyproject.toml                         # Конфигурация Ruff (line-length=100), pytest и coverage
├── requirements.txt                       # Runtime-зависимости веб-сервера (fastapi, uvicorn, python-multipart)
├── requirements-dev.txt                   # Зависимости тестовой среды, API-клиента (httpx) и анализаторов
└── README.md                              # Главная витрина проекта
```

</details>

<details>
<summary><b>Хронология производственной практики (Дни 1–16)</b></summary>

- [x] **День 1:** Анализ предметной области, ролевая модель, спецификация MVP (MoSCoW), инициализация Git.
- [x] **День 2:** Формализация `FR-01`..`FR-12` и `NFR-01`..`NFR-10`, UML Use Case диаграмма.
- [x] **День 3:** Комплект из 10 архитектурных диаграмм (`Class`, `Component`, `Deployment`, `Activity`, `State Machine`, `Communication`, `IDEF0`, `DFD`).
- [x] **День 4:** Стандарты кодирования (`CODING_STANDARDS.md`), реализация модулей `Auth`, `Tasks`, `TimeTracking` (`18` тестов).
- [x] **День 5:** Фасад `TaskPulseApp`, точка входа `main.py`, сквозные сценарии E2E (`26` тестов).
- [x] **День 6:** Отладка через `pdb` (`BUG-001`..`BUG-004`), система логирования с маскировкой секретов (`33` теста).
- [x] **День 7:** Иерархия `DomainError`, централизованные валидаторы (`validators.py`), защита ресурсов `finally` (`42` теста).
- [x] **День 8:** Стратегия тестирования, 16 сценариев, 20 тест-кейсов, матрица трассируемости (`75.0%` охвата FR).
- [x] **День 9:** Ручное и негативное тестирование (`BUG-005`..`BUG-009`), фиксы на ветке `fix/manual-testing` (`46` тестов).
- [x] **День 10:** Настройка `pytest-cov` и GitHub Actions CI, 28 новых unit-тестов (`74` теста, `95.0%` coverage).
- [x] **День 11:** Code Review (32 пункта, `CR-01`..`CR-10`), `Ruff 122 -> 0`, закрытие `BUG-009`, рефакторинг на `refactor/code-quality` (`75` тестов).
- [x] **День 12:** Оценка 12 метрик (`LOC`, `CLOC`, $V(G)$, `PassRate`, `DRE`, `DD`, производительность, `tracemalloc`, UX) на `analysis/quality-metrics`; реализация `R-01`..`R-03` (`77` тестов, `96.0%` coverage).
- [x] **День 13:** Стратегия Git Flow (`GIT_WORKFLOW.md`), ветки `develop` и `feature/*`, PR #2, ручное разрешение merge-конфликта, релиз `v1.0.0` (`78` тестов, `CHANGELOG.md`, `RELEASE_NOTES.md`, GitHub Pages `gh-pages`).
- [x] **День 14:** Пользовательская и техническая документация (`USER_GUIDE.md`, `INSTALLATION_GUIDE.md`, `TROUBLESHOOTING.md`), обновление `README.md` и проверка установки в изолированном `.venv`.
- [x] **День 15:** Презентация (`Project_Presentation.pptx` / `.pdf`, 15 слайдов), текст выступления на 8.5 мин (`Speech.docx`), 18 вопросов комиссии (`Defense_Questions.docx`) и репетиция защиты.
- [x] **Full-Stack Update:** Постоянное хранилище `SQLiteStorage` (`src/infrastructure/database.py`), живой REST API на `FastAPI` (`src/server/`), подключённый Web UI и режим `--web` / `--interactive --db` (`85` тестов, `92.9%` coverage).
- [x] **Team Collab & Linux Deploy:** Регистрация и изоляция cookie-сессий (`web_sessions`), спринты, захват задач, комментарии и файлы, общие и приватные чаты (`/ws`), личные заметки, `Dockerfile` и `deploy/` (`89` тестов, `88.6%` coverage).

</details>

**Текущая веха:** выпущен релиз **`v1.0.0`** и развёрнута полноценная **командная веб-платформа** (`FastAPI` + `WebSocket` + `SQLite` + файловое хранилище + `Web UI` + `Docker/Linux`), проверенная автотестами (`89 passed`, `88.6%`) и живым браузерным E2E.

---

## Участие и лицензия

- Перед отправкой Pull Request ознакомьтесь с [`CONTRIBUTING.md`](CONTRIBUTING.md) и используйте подготовленные шаблоны в [`.github/`](.github/PULL_REQUEST_TEMPLATE.md).
- Проект распространяется под лицензией [`MIT`](LICENSE).
