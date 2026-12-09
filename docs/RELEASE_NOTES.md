# TaskPulse v1.0.0 — Issue Tracker, CLI Kanban & Burndown Analytics

Версия: `1.0.0` (тег `v1.0.0`)
Дата релиза: `2026-12-07`
Репозиторий: https://github.com/PAHAUNITI/taskpulse-tracker
GitHub Pages (статический прототип Web UI): https://pahauniti.github.io/taskpulse-tracker/

---

## 1. Обзор релиза

`v1.0.0` — первый стабильный релиз программного комплекса **TaskPulse**, разработанного в рамках производственной практики (специальность `09.02.07`, студент Коновалов П. С., группа ИСП 431). Ядро приложения реализовано на Python 3.11+ по принципам Clean Architecture с иммутабельными доменными контрактами, 4-ролевой моделью доступа (RBAC), контролем Kanban WIP-лимитов, аналитикой сгорания спринта (Burndown) и автоматическим контуром контроля качества (`pytest` + `pytest-cov` + `Ruff` + GitHub Actions).

---

## 2. Основные возможности v1.0.0

1. **Аутентификация и безопасность доступа (`src/modules/auth/`):**
   - хэширование паролей алгоритмом `PBKDF2-HMAC-SHA256` (`100 000` итераций + уникальная криптографическая соль);
   - сравнение дайджестов через `secrets.compare_digest` (защита от timing-атак);
   - ReDoS-безопасная валидация email и сессионные токены с TTL;
   - 4 роли RBAC: `Administrator`, `Team Lead`, `Developer`, `Observer`.
2. **Kanban-доска и управление задачами (`src/modules/tasks/`):**
   - создание и фильтрация тикетов формата `TP-XXX` с защитой числовых полей от `NaN`/`Inf`/`bool`;
   - матрица допустимых переходов статусов (`BACKLOG -> TODO -> IN_PROGRESS -> CODE_REVIEW -> DONE`);
   - контроль WIP-лимитов колонок и контекстные CLI-подсказки доступных ключей и статусов.
3. **Учёт трудозатрат и Burndown-аналитика (`src/modules/time_tracking/`):**
   - регистрация списаний времени (`Worklog`) с пересчётом оставшейся трудоёмкости;
   - унифицированный русифицированный отчёт `print_burndown_report()` (реализован в `feature/burndown-cli-format` по рекомендации `R-05`).
4. **Диагностика и CLI (`src/main.py`):**
   - режимы `--demo`, `--interactive` и новый флаг `--version` (влит через Pull Request #2 из `feature/cli-version-flag`).

---

## 3. Инструкция по локальному запуску

```bash
# 1. Клонирование репозитория
git clone https://github.com/PAHAUNITI/taskpulse-tracker.git
cd taskpulse-tracker

# 2. (Опционально) Установка инструментов разработки для тестов и линтера
pip install -r requirements-dev.txt

# 3. Проверка версии и конфигурации
python -m src.main --version

# 4. Автоматическая сквозная демонстрация 5 сценариев и Burndown
python -m src.main --demo

# 5. Интерактивное консольное меню
python -m src.main --interactive

# 6. Запуск полного набора проверок (CI Gate)
ruff check src/ tests/ config/
pytest -v --cov=src --cov-branch --cov-report=term-missing
```

---

## 4. Публикация через GitHub Pages и ограничения серверной части

**Почему серверное ядро TaskPulse нельзя запускать напрямую на GitHub Pages:**
GitHub Pages является статическим хостингом (отдаёт только HTML, CSS, JavaScript и медиафайлы по HTTPS) и не предоставляет среды выполнения Python (`CPython`), серверных процессов, хранения переменных окружения (`.env`), постоянной файловой БД (SQLite/PostgreSQL) и записи журналов (`application.log`). Без отдельного backend-сервера (VPS, Docker-хостинга, Render/Railway/Fly.io) браузер не может выполнять серверную криптографию и бизнес-логику `src/`.

**Как выполнена публикация в рамках Задания 9:**
- Основной Python-проект `TaskPulse` сопровождается воспроизводимой инструкцией локального запуска (раздел 3 выше) и конфигурацией окружения (`config/.env.example`, `docker-compose.yml`).
- Дополнительно на отдельной orphan-ветке `gh-pages` размещён автономный **статический интерактивный прототип Web UI** (`index.html`, `./styles/*`, `./js/*`, модель состояния на `localStorage`), доступный по адресу **https://pahauniti.github.io/taskpulse-tracker/** для наглядной демонстрации Kanban-доски, бэклога, Burndown-графика и RBAC в браузере.
