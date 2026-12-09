# Changelog

Все значимые изменения проекта **TaskPulse** документируются в этом файле.
Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/), проект следует [Semantic Versioning 2.0.0](https://semver.org/lang/ru/).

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
