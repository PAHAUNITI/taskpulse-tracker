# Отчёт о выполненном рефакторинге (`REFACTORING_REPORT.md`)

**Проект:** `TaskPulse v1.0.0` | **Базовый коммит:** `5c354ec` | **Ветка рефакторинга:** `refactor/code-quality`  
**Дата:** 04.12.2026 | **Автор:** Коновалов П. С. (ИСП 431)  

---

## 1. Исправленные проблемы и применённые приёмы рефакторинга (Задание 6)

На основании инспекции [`CODE_REVIEW_REPORT.md`](CODE_REVIEW_REPORT.md) и чек-листа [`CODE_REVIEW_CHECKLIST.md`](CODE_REVIEW_CHECKLIST.md) исправлены **9 подтверждённых проблем качества** с применением **5 приёмов рефакторинга** без нарушения внешнего поведения системы:

| ID | Проблема и применённый приём рефакторинга | Изменённые файлы | Суть изменений |
| :--- | :--- | :--- | :--- |
| **CR-01** | **Clean Config / Replace Magic Values:** Настройка окружения и секретов | `config/settings.py` | Переменная `APP_ENV` поставлена первой перед fallback `NODE_ENV`; единая константа `DEFAULT_JWT_SECRET` для `AppConfig` и `load_config()`; добавлено чтение `PASSWORD_SALT_ROUNDS`. |
| **CR-02** | **Remove Duplicate Code:** Дубль валидации email | `src/modules/auth/security.py` | Удалена устаревшая слабая регулярка в `validate_email_format()`; функция теперь делегирует проверку единому доменному валидатору `validate_email_address()`. |
| **CR-03** | **Extract Function + Reuse Domain Logic (DRY):** Дублирование RBAC `OBSERVER` и переходов Kanban | `src/domain/validators.py`, `src/domain/__init__.py`, `src/modules/tasks/service.py`, `src/modules/time_tracking/service.py` | Вынесен общий helper `ensure_not_observer()`; `TaskService.move_task_status()` переведён на переиспользование `contracts.transition_task_status()`. |
| **CR-04** | **Remove Dead Code:** Недостижимая ветка валидации оценки | `src/modules/tasks/validation.py` | Удалён недостижимый `if round(valid_hours * 60) < 1:` после `min_value=0.02`; покрытие файла выросло с `83.3%` до `100.0%`. |
| **CR-05** | **Replace Magic Number with Constant + Format Fix:** Дефолты CLI и `BUG-009` | `src/main.py` | Вынесены `DEFAULT_PROJECT_ID`, `DEFAULT_SPRINT_CAPACITY_HOURS`, `DEFAULT_ESTIMATED_HOURS_INPUT`, `DEFAULT_ADMIN_*`; часы на доске округляются до 2 знаков (`0.02ч` вместо `0.0166667ч`). |
| **CR-06** | **Simplify Conditional:** Согласование `wip_limit_default = 0` (`BUG-009`) | `src/app.py` | При нулевом `wip_limit_default` лимит для `CODE_REVIEW` также устанавливается в `0` (безлимитный режим). |
| **CR-07** | **Replace Magic Number with Constant:** Числовые границы | `src/modules/auth/security.py`, `service.py`, `validators.py`, `validation.py`, `time_tracking/service.py` | Пороги длин паролей (`6`/`128`), логинов (`3`/`50`), минут (`1`/`1440`), соли (`16`) и токенов (`24`) оформлены именованными константами `UPPER_SNAKE_CASE`. |
| **CR-08 / CR-09** | **Clean Unused Imports / Formatting (PEP 8):** Импорты, пробелы, длина строк | Все файлы `src/`, `config/`, `tests/` | Удалены `6` неиспользуемых импортов (`F401`) и переменная `h2 -> _h2` (`RUF059`), устранены `3` пробельных строки (`W293`), отсортированы `20` блоков импорта (`I001`), приведены к `<= 100` символов `57` длинных строк (`E501`). |

---

## 2. Изменения в инфраструктуре качества

- В [`pyproject.toml`](../pyproject.toml) добавлена секция `[tool.ruff]` с порогом `line-length = 100` (по `CODING_STANDARDS.md`), включением проверок стилей, неиспользуемого кода и сложности, отключением ложных предупреждений на кириллицу (`RUF001`–`RUF003`) и исключением `PLR2004` только для тестовых `assert` в `tests/**`.
- В [`requirements-dev.txt`](../requirements-dev.txt) добавлен `ruff>=0.15.0`.
- В [`.github/workflows/tests.yml`](../.github/workflows/tests.yml) добавлен обязательный шаг статического анализа `ruff check src/ tests/ config/` перед запуском тестов.
- Добавлен регрессионный тест `test_bug_009_board_rounding_and_zero_wip_config` в `tests/test_manual_fixes_day9.py`.

---

## 3. Сравнение показателей качества «До» и «После» (Задание 7)

| Показатель | До рефакторинга (`5c354ec`) | После рефакторинга (`refactor/code-quality`) |
| :--- | :---: | :---: |
| **Предупреждения Ruff (`src/`, `tests/`, `config/`, `--line-length 100`)** | `122` | **`0`** (`All checks passed!`) |
| Нарушения длины строки `E501` (`> 100` символов) | `57` | **`0`** |
| Неотсортированные импорты `I001` | `20` | **`0`** |
| Неиспользуемые импорты `F401` и переменные `RUF059` | `7` (`6` + `1`) | **`0`** |
| Магические числа `PLR2004` в рабочем коде `src/` | `2` (`+ дублирующиеся константы`) | **`0`** |
| Дублирующиеся/мёртвые участки (`CR-02`, `CR-03`, `CR-04`) | `3` | **`0`** |
| Выполнено пунктов чек-листа инспекции (из 32) | `20` | **`31`** (`1` неприменим до Web/БД) |
| Результаты автотестов `pytest` | `74 passed` | **`75 passed`** (`0` failed, `95.1%` branch coverage) |
| Демонстрационный сценарий `--demo` | Пройден (`exit code 0`) | **Пройден (`exit code 0`)** |

---

## 4. Какие замечания остались и почему

1. **Количество параметров в сигнатурах (`PLR0913` — 5 методов в `src/`):** функции создания тикетов (`contracts.create_task`, `TaskService.create_task`, `TaskPulseApp.create_ticket`), `AuthService.register_user` и `validate_number_range` принимают по 6–11 параметров. Сознательно не разбивались на DTO-объекты на этом этапе, чтобы не нарушить обратную совместимость контрактов в 75 существующих тестах; запланировано на этап введения REST API DTO-схем.
2. **Неиспользованные функции интерактивного CLI (`_cli_switch_user` в `src/main.py` и консольный хендлер `logger.py`):** выходят за рамки рефакторинга структуры и запланированы на последующее расширение CLI-тестов и UI.
