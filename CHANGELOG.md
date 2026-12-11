# Changelog

Все значимые изменения проекта **TaskPulse** документируются в этом файле.
Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/), проект следует [Semantic Versioning 2.0.0](https://semver.org/lang/ru/).

## [Unreleased] - 2026-12-11 (Team Collaboration & Linux Deploy)

### Added
- **Многопользовательская аутентификация и изоляция сессий:** публичная регистрация (`/api/auth/register`), вход по логину или email (`/api/auth/login`), выход (`/api/auth/logout`), управление ролями (`/api/users/{id}/role`) и постоянное хранение `HttpOnly` cookie-сессий в таблице SQLite `web_sessions` (`src/infrastructure/database.py`, `src/modules/auth/service.py`). В режиме `--no-seed` первый зарегистрированный пользователь получает права `ADMINISTRATOR`, последующие — `DEVELOPER`.
- **Командная работа над задачами и спринтами (`src/infrastructure/collab_store.py`, `src/server/api/collab_routes.py`):**
  - полноценное управление спринтами (`sprints`, создание, активация, фильтрация доски/аналитики, смена спринта у задачи);
  - самостоятельный захват задачи в работу (`POST /api/tasks/{id}/claim`);
  - комментарии к задачам (`task_comments`) и безопасная загрузка/скачивание файлов (`task_attachments` с проверкой расширений, лимитом `MAX_UPLOAD_MB`, UUID-именами на диске и RFC 5987 `Content-Disposition: attachment`).
- **Чаты и личные заметки в реальном времени (`src/server/realtime.py`):** WebSocket-хаб `/ws` (`RealtimeHub`), общий канал команды `#general`, приватные личные диалоги 1-на-1 (`dm:<u1>:<u2>` с защитой от IDOR при рассылке и чтении), индикатор онлайн-пользователей и приватные заметки каждого пользователя (`personal_notes`).
- **Инфраструктура для развёртывания на Linux VPS:** флаг `--no-seed` в `src/main.py`, расширенные настройки окружения в `config/settings.py` и `config/.env.example`, rootless `Dockerfile`, `docker-compose.yml`, `deploy/nginx-taskpulse.conf`, `deploy/taskpulse.service` и руководство [`docs/DEPLOY_LINUX.md`](docs/DEPLOY_LINUX.md).
- **Тестовый набор:** добавлены тесты командного API, безопасности вложений/скачивания и WebSocket-изоляции (`tests/test_collab_api.py`, `tests/test_attachments_and_ws.py`), всего `89` автотестов (`88.6%` branch/statement coverage).

## [1.0.1-dev] - 2026-12-10 (Full-Stack Web & SQLite)

### Added
- Реализован слой постоянного хранения `SQLiteStorage` (`src/infrastructure/database.py`) и предзаполнение демо-окружения (`src/infrastructure/seed.py`): пользователи, задачи (`TP-XXX`), ворклоги, настройки WIP-лимитов, счётчик задач и журнал аудита сохраняются на диск между запусками (`PRAGMA foreign_keys = ON`, параметризованный SQL, потокобезопасность `RLock`).
- Реализован полноценный серверный веб-слой на **FastAPI** (`src/server/app.py`, `src/server/api/routes.py`, `src/server/api/schemas.py`): 11 REST-эндпоинтов (`/api/health`, `/api/state`, `/api/auth/login`, `/api/auth/switch`, `/api/tasks`, `/api/tasks/{id}/status`, `/api/tasks/{id}/assignee`, `/api/tasks/{id}/worklogs`, `/api/tasks/{id}`, `/api/tasks/restore`, `/api/settings/wip`, `/api/demo/reset`), строгая валидация DTO `extra="forbid"`, security-заголовки и `HttpOnly`/`SameSite=lax` cookie-сессии.
- Встроен и подключён живой веб-интерфейс в `src/server/web/` (Kanban-доска, модалки, аналитика Burndown/Timesheet, настройки WIP и аудит), работающий по REST API напрямую с `TaskPulseApp` и `SQLiteStorage` (с сохранением оффлайн-демо fallback на `localStorage` для GitHub Pages).
- Добавлены CLI-флаги `--web`, `--host`, `--port` и `--db` в `src/main.py`, а также файл runtime-зависимостей `requirements.txt` (`fastapi`, `uvicorn`).
- Добавлены интеграционные и API-тесты `tests/test_sqlite_storage.py` и `tests/test_web_api.py` (всего `85` автотестов, покрытие `92.9%`).

### Changed
- Обновлены `TaskPulseApp` (`src/app.py`) и сервисы `AuthService`, `TaskService`, `TimeTrackingService` для опциональной прозрачной синхронизации с `SQLiteStorage` без поломки существующих CLI и in-memory сценариев.

## [1.0.0] - 2026-12-07

### Added
- Реализована модульная архитектура Clean Architecture + Contract-First (`src/domain/`, `src/modules/`, `src/app.py`, `src/infrastructure/`).
- Реализована подсистема аутентификации и RBAC (`PBKDF2-HMAC-SHA256`, `100 000` итераций, защита сверки `secrets.compare_digest`, TTL-сессии, роли `Administrator`, `Team Lead`, `Developer`, `Observer`).
- Реализована Kanban-доска с графом допустимых переходов (`BACKLOG` -> `TODO` -> `IN_PROGRESS` -> `CODE_REVIEW` -> `DONE`), контролем WIP-лимитов и однопроходной фильтрацией задач (`TaskService.filter_tasks`).
- Добавлен модуль учёта трудозатрат (`WorklogService`) и расчёт Burndown-метрик спринта, а также единый русскоязычный форматтер `print_burndown_report()` (`feature/burndown-cli-format`, R-05).
- Добавлен CLI-флаг `--version` в точке входа `src/main.py` для вывода версии и активного окружения из `load_config()` (`feature/cli-version-flag`, PR #2).
- Добавлено структурированное логирование с маскировкой конфиденциальных полей (`SensitiveDataFilter`) и централизованная иерархия исключений `DomainError`.
- Настроен пакет тестирования и CI: `pytest` + `pytest-cov` (покрытие ветвлений), `ruff` и GitHub Actions (`.github/workflows/tests.yml`).
- Опубликован статический интерактивный прототип Web UI на отдельной ветке `gh-pages` для демонстрации Kanban-интерфейса.
- Подготовлена проектная документация: `docs/GIT_WORKFLOW.md`, `docs/CODING_STANDARDS.md`, `docs/CODE_REVIEW_REPORT.md`, `docs/testing/*`, `docs/metrics/*`, `docs/diagrams/*`.

### Changed
- Вынесен фасад `TaskPulseApp` с внедрением зависимостей (DI) и унифицированным управлением сессиями.
- Проведён рефакторинг по итогам Code Review (`CR-01`..`CR-10`) и аудита метрик (`R-01`..`R-03`): сокращена цикломатическая сложность `TaskService.filter_tasks` ($V(G)$ с `9` до `2`), добавлены контекстные подсказки задач и допустимых переходов в интерактивном CLI.
- Обновлена конфигурация CI (`.github/workflows/tests.yml`) для автоматической проверки веток `main`, `develop` и `release/*`.

### Fixed
- Устранены дефекты `BUG-001`..`BUG-009`: защита от дублирующегося email (регистронезависимая нормализация и ReDoS-безопасная валидация), запрет `NaN`/`Inf`/`bool` в оценках и списании времени, корректная очистка ресурсов логирования в блоке `finally`.
- Исправлено поведение интерактивного CLI при пустой доске или недопустимом переходе статуса (информативные подсказки вместо неясного отказа).

[1.0.0]: https://github.com/PAHAUNITI/taskpulse-tracker/releases/tag/v1.0.0
