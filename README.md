# TaskPulse (DevFlow Tracker) ⚡

> **Легковесная система контроля и распределения задач для командной разработки (Lightweight Issue Tracker / Kanban)**  
> Проект разрабатывается в рамках производственной практики по специальности **09.02.07 «Информационные системы и программирование»** (группа ИСП 431).  
> **Автор:** Коновалов П.С.  
> **Руководитель практики:** Роман Владимирович  

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Status: Day 12 Complete](https://img.shields.io/badge/Status-Day%2012%20Quality%20Metrics-success.svg)](#)
[![Architecture: Facade + DI](https://img.shields.io/badge/Architecture-Facade%20%2B%20DI%20Container-blueviolet.svg)](#)
[![Coding Standards: ECC](https://img.shields.io/badge/Standard-CODING__STANDARDS.md-orange.svg)](docs/CODING_STANDARDS.md)
[![Tests: 77 Passed (96.0% Br)](https://img.shields.io/badge/Tests-77%20Passed%20(96.0%25%20Branches)-brightgreen.svg)](#)
[![Ruff: 0 Errors](https://img.shields.io/badge/Ruff-0%20Errors-brightgreen.svg)](pyproject.toml)

---

## 📌 О проекте

**TaskPulse** — это специализированная система оперативного управления задачами и спринтами, спроектированная как высокопроизводительный и эргономичный аналог *Linear* и *Jira* для небольших IT-команд (3–10 разработчиков), студенческих проектных объединений и инди-студий.

### Проблема, которую решает продукт:
В коллективной разработке ПО ключевым узким местом выступает **информационная фрагментация**: задачи ведутся в громоздких трекерах (Jira, Trello), обсуждение идет в мессенджерах (Telegram, Discord), а фиксация кода — в Git-серверах (GitHub, GitLab). Возникает рассинхрон между требованиями, кодом и трудозатратами. Существующие корпоративные ALM-системы перегружены (Overengineering), требуют 4–8 ГБ памяти под JVM и заблокированы санкциями.

### Цели разработки:
* Создание легковесного автономного трекера задач с потреблением RAM до 200–512 МБ в Docker.
* Обеспечение сквозной трассируемости: **«Задача ↔ Git-коммит ↔ Списанное время»**.
* Внедрение наглядного контроля нагрузки: интерактивный Kanban с WIP-лимитами, Burndown-диаграммы и табели Timesheet.

---

## 👥 Роли пользователей (RBAC)

1. 👑 **Администратор системы (System Administrator):** Управление аккаунтами пользователей, проектами, системными токенами Git и аудитом безопасности.
2. 🎯 **Тимлид / Менеджер проекта (Team Lead / PM):** Планирование и запуск спринтов, приоритеты бэклога, распределение исполнителей, аналитика Burndown и Timesheet, контроль WIP-лимитов.
3. 💻 **Разработчик / Исполнитель (Developer):** Создание тикетов, смена статусов на Kanban-доске, списание затраченных часов (Worklog), связка веток и коммитов.
4. 👁️ **Наблюдатель / Куратор (Observer / Mentor):** Режим «только чтение», аудит успеваемости, просмотр графиков сгорания задач, выгрузка сводных отчетов.

---

## 🏗 Архитектура и интеграция модулей (День 5)

В соответствии с Clean Architecture и стандартом **[docs/CODING_STANDARDS.md](docs/CODING_STANDARDS.md)** подсистемы объединены через централизованный фасад:

1. **Фасад приложения и DI-контейнер (`src/app.py` — `TaskPulseApp`):**
   * Централизованное внедрение зависимостей: `AuthService`, `TaskService`, `TimeTrackingService`;
   * Управление сессионным контекстом (`current_user`, `current_session`);
   * Высокоуровневые фасады для создания тикетов, переходов статусов и списания часов;
   * Покрытие тестами: **100%**.
2. **Модуль аутентификации и RBAC (`src/modules/auth/`):**
   * Хэширование паролей PBKDF2-HMAC-SHA256 (100 000 итераций) с солью и защита от Timing Attacks;
   * Выдача сессионных токенов с контролем срока жизни (`expires_at`);
   * Ролевой контроль доступа (RBAC).
3. **Модуль задач и Kanban-доски (`src/modules/tasks/`):**
   * Жизненный цикл задач (`Backlog` -> `To Do` -> `In Progress` -> `Code Review` -> `Done`);
   * Фильтрация и полнотекстовый поиск тикетов (`filter_tasks()`);
   * Строгий контроль лимитов незавершенного производства (WIP-лимиты) с защитой от перегрузки колонок.
4. **Модуль учета трудозатрат и аналитики (`src/modules/time_tracking/`):**
   * Регистрация записей списания времени (`Worklog`);
   * Автоматический пересчет агрегатов задачи (`spent_minutes` и `remaining_minutes`);
   * Аналитический расчет Burndown спринта (`calculate_sprint_burndown()`).

---

## 🚀 Запуск и тестирование

### 1. Автоматический сквозной прогон (5 сценариев интеграции):
```bash
python -m src.main
```
или с явным флагом:
```bash
python -m src.main --demo
```

### 2. Интерактивный консольный интерфейс (CLI):
```bash
python -m src.main --interactive
```

### 3. Автоматизированные тесты, статический анализ и CI (`ruff` + `pytest` + `pytest-cov`):
```bash
ruff check src/ tests/ config/
pytest -v --cov=src --cov-branch --cov-report=term-missing
```
*Результат:* **Ruff: 0 errors (`All checks passed!`)**, **77 passed (`96.0%` branch coverage)**, CI настроено в [`.github/workflows/tests.yml`](.github/workflows/tests.yml).

---

## 📂 Структура проекта

```text
taskpulse-tracker/
├── .github/workflows/tests.yml            # GitHub Actions CI (push/PR -> pytest --cov-branch)
├── config/                                # Конфигурация приложения
│   ├── .env.example                       # Шаблон переменных окружения
│   └── settings.py                        # Модуль загрузки настроек (AppConfig + LOG_FILE)
├── docs/                                  # Проектная документация и отчеты
│   ├── CODING_STANDARDS.md                # Официальный стандарт кодирования проекта
│   ├── CODE_REVIEW_CHECKLIST.md           # Чек-лист инспекции исходного кода (32 пункта, День 11)
│   ├── CODE_REVIEW_REPORT.md              # Отчёт о Code Review и анализе Ruff (CR-01..CR-10)
│   ├── REFACTORING_REPORT.md              # Отчёт о рефакторинге и сравнении До/После (День 11)
│   ├── requirements/                      # Спецификация требований (functional.md, non-functional.md)
│   ├── testing/                           # Документация и результаты тестирования (Дни 8–10)
│   │   ├── TEST_STRATEGY.md               # Стратегия тестирования (реальный скоуп CLI/ядра и исключения)
│   │   ├── TEST_SCENARIOS.md              # 16 тестовых сценариев (TS-01..TS-16)
│   │   ├── TEST_CASES.md                  # 20 воспроизводимых тест-кейсов (TC-01..TC-20)
│   │   ├── TEST_DESIGN.md                 # Методы тест-дизайна (EP, BVA, Decision Table, State Transition)
│   │   ├── TRACEABILITY_MATRIX.md         # Матрица трассируемости FR-01..FR-12 и расчёт покрытия (75.0%)
│   │   ├── TEST_EXECUTION_REPORT.md       # Протокол ручного прогона Дня 9 (20 TC + 10 NEG, ретест)
│   │   ├── BUG_REPORTS.md                 # Баг-репорты и классификация дефектов (BUG-005..BUG-009)
│   │   ├── UNIT_TEST_REPORT.md            # Отчёт автоматических модульных тестов Дня 10 (UT-01..UT-20)
│   │   ├── COVERAGE_REPORT.md             # Анализ покрытия Statements/Branches/Functions/Lines Дня 10
│   │   └── screenshots/                   # Скриншоты ручного и автоматического тестирования и CI
│   ├── metrics/                           # Оценка качества и метрики ПО (День 12)
│   │   ├── METRICS_PLAN.md                # Выбор и обоснование 12 метрик (M-01..M-12)
│   │   ├── CODE_METRICS.md                # LOC, CLOC, L_avg, сложность Маккейба V(G) и coupling
│   │   ├── PERFORMANCE_REPORT.md          # 5 замеров операций и профилирование RAM (tracemalloc)
│   │   ├── UX_REPORT.md                   # Оценка 3 UX-сценариев в CLI и эффект улучшений R-01
│   │   └── QUALITY_ASSESSMENT.md          # PassRate/DRE/DD, сводная таблица, рекомендации До/После
│   ├── diagrams/                          # Диаграммы UML, DFD/IDEF0 и скриншоты тестов/документации
│   └── reports/                           # Официальные отчеты по дням практики (.docx)
│       ├── day-1-report.docx              # Отчет за День 1
│       ├── day-2-report.docx              # Отчет за День 2
│       ├── day-3-report.docx              # Отчет за День 3
│       ├── day-4-report.docx              # Отчет за День 4
│       ├── day-5-report.docx              # Отчет за День 5 (Интеграция)
│       ├── day-6-report.docx              # Отчет за День 6 (Отладка и логирование)
│       ├── day-7-report.docx              # Отчет за День 7 (Исключения и валидация)
│       ├── day-8-report.docx              # Официальный отчет за День 8 (Стратегия и тест-кейсы)
│       ├── day-9-report.docx              # Официальный отчет за День 9 (Ручное тестирование и фиксы)
│       ├── day-10-report.docx             # Официальный отчет за День 10 (Автотесты и CI)
│       ├── day-11-report.docx             # Официальный отчет за День 11 (Инспекция кода и рефакторинг)
│       └── day-12-report.docx             # Официальный отчет за День 12 (Метрики качества ПО)
├── src/                                   # Исходный код программного комплекса
│   ├── app.py                             # Фасад приложения и DI (TaskPulseApp)
│   ├── main.py                            # Единая точка запуска (глобальный try/except/finally)
│   ├── infrastructure/                    # Инфраструктурный слой
│   │   └── logger.py                      # Система логирования (application.log + Masking + StorageError)
│   ├── client/types/index.ts              # Каркас клиентских типов TypeScript
│   ├── server/api/routes.py               # Каркас серверных маршрутов API
│   ├── modules/                           # Функциональные программные модули
│   │   ├── auth/                          # Модуль 1: Аутентификация, RBAC и ConflictError
│   │   ├── tasks/                         # Модуль 2: Задачи, Kanban, NotFoundError и WIP-лимиты
│   │   └── time_tracking/                 # Модуль 3: Учет времени, валидация DONE и Burndown
│   └── domain/                            # Доменная модель и контракты (SSOT)
│       ├── contracts.py                   # Frozen dataclass сущности и чистые функции
│       ├── exceptions.py                  # Иерархия DomainError (9 пользовательских классов)
│       └── validators.py                  # Централизованные валидаторы типов, длин, форматов и границ
├── tests/                                 # Автоматические тесты (77 тестов, 96.0% branch coverage)
│   ├── unit/                              # Изолированные unit-тесты Дня 10 (security, validators, tasks, analytics)
│   │   ├── test_security_and_auth_unit.py
│   │   ├── test_validation_and_tasks_unit.py
│   │   └── test_analytics_and_worklogs_unit.py
│   ├── test_domain_contracts.py           # 9 тестов доменных контрактов
│   ├── test_modules_day4.py               # 9 тестов изолированных модулей
│   ├── test_integration_day5.py           # 8 тестов сквозной интеграции и CLI
│   ├── test_debugging_and_logging_day6.py # 7 тестов отладки багов и системы логирования
│   ├── test_exceptions_and_validation_day7.py # 9 тестов исключений и граничной валидации
│   └── test_manual_fixes_day9.py          # 5 регрессионных тестов исправлений Дней 9 и 11 (BUG-005..009)
├── .gitignore                             # Настройки исключений Git (включая *.log)
├── pyproject.toml                         # Конфигурация Ruff, pytest и branch coverage (Дни 10–11)
├── requirements-dev.txt                   # Зависимости тестовой среды, Ruff и генераторов отчетов
├── docker-compose.yml                     # Сценарий оркестрации контейнеров
└── README.md                              # Главный файл документации репозитория
```

---

## 📅 Дорожная карта практики

- [x] **День 1:** Выбор темы, анализ предметной области, роли участников, спецификация MVP (MoSCoW), инициализация Git-репозитория.
- [x] **День 2:** Формализация функциональных (FR-01..FR-12) и нефункциональных требований (NFR-01..NFR-10), построение UML Use Case диаграммы, организация структуры проекта.
- [x] **День 3:** Комплексное проектирование программной системы: разработка комплекта из 10 диаграмм (Class, Component, Deployment, Activity, State Machine, Communication, IDEF0 A-0, IDEF0 A0, DFD 0, DFD 1) и официального отчета.
- [x] **День 4:** Организация структуры проекта, определение стандартов кодирования (CODING_STANDARDS.md), программная реализация 3 модулей (Auth, Tasks, TimeTracking) и первичное тестирование (18 тестов, 89% покрытия).
- [x] **День 5:** Завершение разработки модулей (поиск задач, Burndown аналитика), создание точки входа (main.py), фасад (app.py), интеграция компонентов, тестирование 5 сквозных сценариев (26 тестов, 91% coverage) и подготовка официального отчета.
- [x] **День 6:** Отладка через `pdb` (4 точки останова), устранение выявленных ошибок (`BUG-001`..`BUG-004`), внедрение системы логирования `application.log` с маскировкой секретов и повторное тестирование (33 теста, 90% coverage).
- [x] **День 7:** Иерархия пользовательских исключений (`DomainError` -> 8 классов, безопасные `user_message`), централизованная валидация (`validators.py`), блоки `try/except/finally` во всех модулях, обновление UML-диаграмм и тестирование 8+ сценариев исключений (42 теста, 91% coverage).
- [x] **День 8:** Стратегия тестирования (`TEST_STRATEGY.md`), 16 тестовых сценариев (`TEST_SCENARIOS.md`), 20 воспроизводимых тест-кейсов (`TEST_CASES.md`), применение 4 методов тест-дизайна (`TEST_DESIGN.md`), матрица трассируемости и честный расчёт покрытия функциональных требований — 75.0% (`9/12` FR) в `TRACEABILITY_MATRIX.md`, подготовка тестовой среды к Дню 9.
- [x] **День 9:** Ручное тестирование 20 тест-кейсов и 10 негативных проверок (`TEST_EXECUTION_REPORT.md`), оформление 5 реальных баг-репортов (`BUG_REPORTS.md`), исправление 4 приоритетных дефектов (`BUG-005`..`BUG-008`) в ветке `fix/manual-testing`, повторное тестирование и регрессия (`46 passed`, `90%` coverage).
- [x] **День 10:** Настройка автоматизированного тестирования для Python (`pytest` + `pytest-cov`, `pyproject.toml`, `requirements-dev.txt`), 28 новых unit-прогонов в `tests/unit/` (74/74 `Passed`, `Statements: 95.0%`, `Branches: 93.8%`, `Functions: 98.8%`), отчёты `UNIT_TEST_REPORT.md` и `COVERAGE_REPORT.md`, настройка GitHub Actions CI (`.github/workflows/tests.yml`, прогон `#1` — `Success`) и проверка блокировки сбоя теста.
- [x] **День 11:** Инспекция исходного кода по 32-пунктовому чек-листу (`CODE_REVIEW_CHECKLIST.md`), ручной и автоматический анализ `Ruff 0.17.6` (`CODE_REVIEW_REPORT.md`, выявлено `CR-01`..`CR-10` и `122` замечания), рефакторинг на ветке `refactor/code-quality` (`REFACTORING_REPORT.md`, конфиг, DRY `ensure_not_observer()`, удаление мёртвого кода и дублей, фикс `BUG-009`, PEP 8), настройка `[tool.ruff]` в `pyproject.toml` и CI, итоговый прогон: `Ruff 0 errors`, `75 passed` (`95.1%` branch coverage), `--demo PASS`.
- [x] **День 12:** Оценка качества ПО по 12 метрикам (`docs/metrics/`: `METRICS_PLAN.md`, `CODE_METRICS.md`, `PERFORMANCE_REPORT.md`, `UX_REPORT.md`, `QUALITY_ASSESSMENT.md`) на ветке `analysis/quality-metrics`: измерены `LOC`/`CLOC`/`L_avg`, сложность Маккейба $V(G)$, `PassRate = 100%`, `DRE = 100%` (`9/9`), `DD = 5.63` деф./KLOC, 5 серий замеров скорости и RAM `tracemalloc`, 3 UX-сценария CLI; реализованы улучшения `R-01`..`R-03` (подсказки CLI, оптимизация `filter_tasks` со снижением пикового $V_{AST}(G)$ `9 -> 6`, уменьшение UX-шагов `-15.2%`), повторная проверка: `Ruff 0 errors`, `77 passed` (`96.0%` coverage).

---

## 📄 Лицензия
Проект распространяется под лицензией MIT.
