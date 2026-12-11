# Руководство по установке, настройке и запуску «TaskPulse»

**Программный продукт:** `TaskPulse` (Issue Tracker & Kanban Platform)  
**Актуальная версия:** `1.0.0` (релиз `v1.0.0`)  
**Дата актуализации:** `08.12.2026`

---

## 1. Системные требования и технологический стек

### 1.1. Минимальные и рекомендуемые аппаратные требования
- **Процессор:** 64-битный x86_64 или ARM64 (от 1.5 ГГц, 2 ядра).
- **Оперативная память (RAM):** от 512 МБ свободной памяти (в профилировании `tracemalloc` ядро потребляет ~125 КБ под рабочие структуры; запас нужен для Python, IDE и инструментов тестирования).
- **Свободное место на диске:** от 150 МБ для исходного кода, виртуального окружения `.venv` и зависимостей разработки.
- **Сеть:** доступ в интернет только на этапе клонирования репозитория из GitHub и установки пакетов `pip`.

### 1.2. Требования к операционной системе и базовому ПО
- **Поддерживаемые ОС:** Windows 10 / 11 (x64), Linux (Ubuntu 22.04+, Debian 12+, Fedora), macOS 13+.
- **Обязательное системное ПО:**
  - **Python `>= 3.11`** (основная целевая и проверенная платформа — **Python `3.12.10`**);
  - **Git `>= 2.30`** для клонирования и обновления версий;
  - менеджер пакетов **`pip`** и модуль **`venv`** (входят в стандартный дистрибутив Python).

### 1.3. Перечень компонентов и зависимостей (`requirements.txt` и `requirements-dev.txt`)
Ядро доменной логики (`src/domain/`, `src/modules/`, CLI `--demo`/`--interactive`) и конфигуратор `config/` опираются на **стандартную библиотеку Python** (включая встроенный `sqlite3`).

Для запуска Full-Stack веб-сервера (`--web`) используются зависимости из [`requirements.txt`](../requirements.txt), а для автотестов, анализа покрытия, линтера и генерации отчётов — [`requirements-dev.txt`](../requirements-dev.txt):

| Пакет | Минимальная версия | Проверено на | Назначение в проекте |
| :--- | :--- | :--- | :--- |
| `fastapi` | `>= 0.115.0` | `0.143.2` | REST API, WebSocket `/ws` и раздача веб-интерфейса в режиме `--web` |
| `uvicorn` | `>= 0.30.0` | `0.54.0` | ASGI-сервер для локального и серверного запуска приложения |
| `python-multipart` | `>= 0.0.12` | `0.0.32` | Парсинг `multipart/form-data` при загрузке вложений к задачам |
| `httpx` | `>= 0.28.0` | `0.28.1` | Тестирование REST API через `fastapi.testclient.TestClient` |
| `pytest` | `>= 9.0.0` | `9.2.0` | Запуск `89` модульных, интеграционных, SQLite и WebSocket/API-тестов |
| `pytest-cov` | `>= 7.0.0` | `7.1.0` | Расчёт покрытия строк и условных ветвлений (`--cov-branch`) |
| `ruff` | `>= 0.15.0` | `0.15+ / CI` | Статический анализатор кода и проверка правил сложности `C901` |
| `python-docx` | `>= 1.2.0` | `1.2.0` | Программная генерация отчётов практики `.docx` (в `scripts/reports/`) |
| `pillow` | `>= 12.0.0` | `12.x` | Рендеринг визуальных отчётных скриншотов (в `scripts/visuals/`) |
| `python-pptx` | `>= 1.0.0` | `1.0+` | Программная сборка презентации защиты проекта (в `scripts/reports/`) |

---

## 2. Получение исходного кода

Откройте терминал (PowerShell в Windows или bash в Linux/macOS) в каталоге для проектов и клонируйте стабильную ветку `main` или тег релиза `v1.0.0`:

```bash
# Вариант 1: Клонирование ветки main
git clone https://github.com/PAHAUNITI/taskpulse-tracker.git
cd taskpulse-tracker

# (Опционально) Переключение строго на релизный тег v1.0.0
git checkout v1.0.0
```

Проверьте версию Python:
```bash
python --version
```
Ожидаемый вывод: `Python 3.11.x` или `Python 3.12.x` (в Windows при необходимости используйте `py -3.12 --version`).

---

## 3. Создание виртуального окружения и установка зависимостей

Рекомендуется изолировать зависимости в локальном каталоге `.venv` внутри проекта:

**Для Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```
*(Если PowerShell запрещает запуск локальных скриптов `Activate.ps1`, выполните один раз `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` или вызывайте интерпретатор напрямую через `.\.venv\Scripts\python.exe`.)*

**Для Linux / macOS (bash / zsh):**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

---

## 4. Настройка конфигурационных файлов и БД

### 4.1. Переменные окружения (`config/settings.py` и `config/.env.example`)
Загрузчик `load_config()` в [`config/settings.py`](../config/settings.py) читает переменные окружения со следующими безопасными значениями по умолчанию (поэтому приложение запускается «из коробки» даже без создания `.env`):

| Переменная | Значение по умолчанию (`dev`) | Пример в `.env.example` (`prod`) | Описание |
| :--- | :--- | :--- | :--- |
| `APP_NAME` | `TaskPulse` | `TaskPulse` | Отображаемое имя приложения |
| `APP_VERSION` | `1.0.0` | `1.0.0` | Текущая версия сборки (`--version`) |
| `APP_ENV` / `NODE_ENV` | `development` | `production` | Среда запуска (`development` / `production`) |
| `DATABASE_URL` | `sqlite:///taskpulse.db` | `sqlite:///data/taskpulse.db` | Путь к SQLite-базе данных |
| `UPLOAD_DIR` | `uploads` | `data/uploads` | Каталог безопасного хранения файловых вложений |
| `MAX_UPLOAD_MB` | `10` | `10` | Лимит размера одного вложения в МБ |
| `WIP_LIMIT_DEFAULT` | `3` | `3` | Дефолтный WIP-лимит для колонок |
| `PASSWORD_SALT_ROUNDS` | `100000` | `100000` | Количество итераций PBKDF2-HMAC-SHA256 |
| `TASKPULSE_SEED_DEMO` | `true` (в dev) / `false` (в prod) | `false` | Заполнять ли пустую БД демо-учётками и задачами |
| `TASKPULSE_ALLOW_DEMO_SWITCH` | `true` (в dev) / `false` (в prod) | `false` | Показывать ли быструю смену демо-профиля без пароля |
| `TASKPULSE_PUBLIC_REGISTER` | `true` | `true` | Разрешить ли самостоятельную регистрацию новых участников |
| `ALLOWED_ORIGINS` | — | `https://your-domain.example` | Список разрешённых CORS Origin через запятую |
| `LOG_FILE` | `application.log` | `data/application.log` | Путь к журналу событий приложения |
| `LOG_LEVEL` | `DEBUG` | `INFO` | Уровень детализации логов (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |

`config/settings.py` автоматически подгружает `.env` из корня проекта или `config/.env`, если переменные не переданы извне. **Файл `.env` добавлен в `.gitignore` и не должен попадать в Git.**

> Для продакшен-развёртывания на **Linux VPS** (через Docker Compose или `systemd` + `Nginx` с TLS и WebSocket `/ws`) используйте отдельную инструкцию [`docs/DEPLOY_LINUX.md`](DEPLOY_LINUX.md).

### 4.2. База данных SQLite (`SQLiteStorage`) и режимы изоляции
- При запуске **`--web`** или **`--interactive --db`** приложение автоматически создаёт и использует локальную базу данных **SQLite** (по умолчанию файл `taskpulse.db` в корне репозитория либо путь из `DATABASE_URL`). Пользователи, задачи (`TP-XXX`), списания времени (`Worklog`), WIP-лимиты, счётчик тикетов и аудит-логи сохраняются на диск и доступны одновременно из Web UI и CLI (`--interactive --db`).
- При запуске **`--demo`** или обычного **`--interactive`** (без `--db`) ядро работает в изолированном in-memory режиме, чтобы демонстрационные прогоны не изменяли рабочую БД.

---

## 5. Запуск приложения

Все команды запускаются строго из корневой директории `taskpulse-tracker/`:

```bash
# 1. Просмотр текущей версии и активного окружения
python -m src.main --version

# 2. Запуск Full-Stack веб-приложения (демо-режим или чистая БД --no-seed)
python -m src.main --web --port 8000
python -m src.main --web --host 0.0.0.0 --port 8000 --no-seed

# 3. Интерактивное консольное меню (в памяти или с общей БД SQLite)
python -m src.main --interactive
python -m src.main --interactive --db

# 4. Автоматический сквозной прогон 5 сценариев и Burndown-аналитики
python -m src.main --demo
```

*(В Windows без активации `.venv` команды можно вызывать напрямую: `.\.venv\Scripts\python.exe -m src.main --web`.)*

---

## 6. Проверка успешности установки

Выполните три контрольные команды подряд:

1. **Проверка версии CLI:**
   ```bash
   python -m src.main --version
   ```
   Ожидаемый результат: `TaskPulse v1.0.0 (development)`, код возврата `0`.
2. **Проверка статического анализатора:**
   ```bash
   ruff check src/ tests/ config/
   ```
   Ожидаемый результат: `All checks passed!`.
3. **Проверка комплекта автотестов и покрытия:**
   ```bash
   pytest -v --cov=src --cov-branch --cov-report=term-missing
   ```
   Ожидаемый результат: все `89` тестов имеют статус `PASSED`, итоговое покрытие ветвлений и инструкций — `88.6%`.

Дополнительно проверьте, что после запуска `--demo` в корне каталога появился файл журнала `application.log` (закрывается корректно при завершении).

---

## 7. Обновление и удаление приложения

### 7.1. Обновление до новой версии
Чтобы получить актуальные изменения или переключиться на новый релизный тег:
```bash
git fetch origin --tags
git checkout main
git pull origin main
pip install -r requirements-dev.txt
pytest -q
```

### 7.2. Удаление приложения
Приложение не вносит записей в системный реестр ОС и не устанавливает глобальных служб. Для полного удаления достаточно:
1. Деактивировать виртуальное окружение (если активно):
   ```bash
   deactivate
   ```
2. Закрыть терминалы, использующие каталог проекта и файл `application.log`.
3. Удалить папку репозитория целиком (в Windows обязателен флаг `-Force`, поскольку внутренние файлы каталога `.git\objects\` имеют атрибут «Только чтение»):
   - **Windows PowerShell:** `Remove-Item -Recurse -Force path\to\taskpulse-tracker`
   - **Linux / macOS:** `rm -rf /path/to/taskpulse-tracker`
