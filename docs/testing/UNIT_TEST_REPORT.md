# Отчёт по автоматизированному модульному тестированию (`UNIT_TEST_REPORT.md`)

**Проект:** Система контроля и распределения задач для командной разработки — `TaskPulse v1.0.0`  
**Дата:** 03.12.2026  
**Ветка разработки:** `feature/automated-testing`  
**Инструмент тестирования:** `pytest 9.2.0` + `pytest-cov 7.1.0` (Python-аналог `Vitest` + `@vitest/coverage-v8`)

---

## 1. Обоснование выбора тестового инструмента и настройка среды

Поскольку программный комплекс **TaskPulse** написан на языке **Python 3.12** (а не на JavaScript/TypeScript), согласно заданию вместо `Vitest` выбран и настроен стандартный промышленный инструмент Python-экосистемы — **`pytest` + `pytest-cov` (`coverage.py`)**:
- В корень репозитория добавлен единый конфигурационный файл [`pyproject.toml`](../../pyproject.toml) с настройками `[tool.pytest.ini_options]` (`pythonpath = ["."]`, `testpaths = ["tests"]`, `addopts = "-ra --strict-markers"`) и `[tool.coverage.run]` (`branch = true` для замера Branch Coverage).
- Зафиксированы зависимости тестирования в [`requirements-dev.txt`](../../requirements-dev.txt) (`pytest>=9.0.0`, `pytest-cov>=7.0.0`).
- Выделен отдельный каталог модульных тестов [`tests/unit/`](../../tests/unit/) с тремя тематическими файлами:
  - `tests/unit/test_security_and_auth_unit.py`
  - `tests/unit/test_validation_and_tasks_unit.py`
  - `tests/unit/test_analytics_and_worklogs_unit.py`

---

## 2. Анализ проекта и выбор функций для автоматизации (Задание 1)

Из ядра системы выбраны **7 функциональных групп** (при минимуме 5), имеющих чёткие входные/выходные контракты, граничные значения и критическое влияние на надёжность:

| ID | Модуль и функция / метод | Назначение | Причина автоматизации |
| :--- | :--- | :--- | :--- |
| **UT-01** | `hash_password` / `verify_password` (`src/modules/auth/security.py`) | Криптостойкое хэширование PBKDF2-HMAC-SHA256 и сверка паролей | Критически важная функция безопасности; ранее модуль был покрыт всего на 68% |
| **UT-02** | `AuthService` (`authenticate`, `is_session_valid`, `verify_role_access`, `get_user_by_username`) | Проверка пароля, активности токена и прав RBAC | Ошибка в проверке токена или ролей открывает несанкционированный доступ |
| **UT-03** | `validate_optional_text` / `validate_number_range` (`src/domain/validators.py`) | Проверка необязательного текста, целочисленных и граничных значений | Много граничных случаев (`None`, `max_len`, `integer_only`, выход за диапазон) |
| **UT-04** | `TaskService.set_wip_limit`, `get_task`, `save_task` (`src/modules/tasks/service.py`) | Настройка WIP-лимитов Тимлидом и доступ к хранилищу задач | Непокрытые ранее ветки `PermissionDeniedError` и `NotFoundError` |
| **UT-05** | `TaskService.filter_tasks`, `move_task_status`, `assign_task` (`src/modules/tasks/service.py`) | Фильтрация по критериям, смена статусов и назначение исполнителя | Проверка идемпотентности, RBAC-запрета для `OBSERVER` и фильтров |
| **UT-06** | `calculate_task_progress`, `calculate_user_total_hours`, `calculate_sprint_burndown` | Аналитические расчёты прогресса, часов сотрудника и Burndown | Возможны ошибки деления на ноль (`estimated <= 0`), перерасхода (`>100%`) и границ ёмкости |
| **UT-07** | `TimeTrackingService.log_work`, `get_worklogs_by_task`, `get_worklogs_by_user` | Списание трудозатрат и выборка записей Worklog | Границы `1..1440` минут, блокировка роли `OBSERVER` и фильтрация по ID |

---

## 3. Результаты разработки и выполнения модульных тестов (Задания 3–4)

Разработано **20 именованных тест-кейсов `UT-01`..`UT-20`** (с учётом параметризации `pytest` это **28 новых тестовых прогонов**), увеличивших общую базу автотестов с **46** до **74 тестов**. Все 74 теста пройдены без ошибок (`74 passed in 6.05s`).

| ID теста | Проверяемая функция / метод | Ожидаемый результат | Фактический результат | Статус |
| :--- | :--- | :--- | :--- | :---: |
| **UT-01** | `hash_password` + `verify_password` | Успешное хэширование границ 6 и 128 симв., уникальная соль | Хэш 64 hex, разные соли, `verify_password == True` | **Passed** |
| **UT-02** | `hash_password` (5 невалидных прогонов) | Исключение `ValueError` при `""`, `"   "`, `int`, `5` и `129` симв. | Во всех 5 случаях выброшен `ValueError` | **Passed** |
| **UT-03** | `verify_password` | `False` при неверном пароле и повреждённой не-hex соли | Оба вызова безопасно вернули `False` | **Passed** |
| **UT-04** | `validate_email_format` | `True` для валидного email; `False` для `""`, пробелов, `None`, мусора | Все 5 проверок вернули ожидаемый bool | **Passed** |
| **UT-05** | `AuthService.register_user` (роль) | `ValidationError` при передаче строки вместо `UserRole` | Выброшен `ValidationError` («Некорректная роль») | **Passed** |
| **UT-06** | `AuthService.authenticate` | `ValidationError` на пробельном пароле, `AuthenticationError` на призраке | Оба доменных исключения получены | **Passed** |
| **UT-07** | `is_session_valid`, `get_user_by_username` | `True` для живого токена, `False` для `""`/чужого, `None` для отсутствующего | Точное соответствие возвращаемых значений | **Passed** |
| **UT-08** | `AuthService.verify_role_access` | Допуск `TEAM_LEAD`, `PermissionDeniedError` для `DEVELOPER` | Разрешено для `TEAM_LEAD`, `PermissionDeniedError` для `DEVELOPER` | **Passed** |
| **UT-09** | `validate_optional_text` | `""` при `None`, успех на границе `10`, `ValidationError` при `int` и `11` симв. | Все проверки совпали | **Passed** |
| **UT-10** | `validate_number_range` | Границы `0` и `100` ок; `3.5` (`integer_only=True`) и `-1` -> `ValidationError` | Все проверки совпали | **Passed** |
| **UT-11** | `TaskService.set_wip_limit` | Успех для `TEAM_LEAD`, `PermissionDeniedError` для `DEV`, `ValidationError` на статус | Лимит стал `5`, невалидные вызовы отклонены | **Passed** |
| **UT-12** | `TaskService.create_task` | `ValidationError` при строковом `"URGENT"` вместо `TaskPriority` | Выброшен `ValidationError` | **Passed** |
| **UT-13** | `TaskService.get_task`, `save_task` | Успех `TP-101`, `NotFoundError` для отсутствующих ID | Оба вызова для `999` выбросили `NotFoundError` | **Passed** |
| **UT-14** | `TaskService.move_task_status`, `assign_task` | Идемпотентность `BACKLOG -> BACKLOG`; `PermissionDeniedError` для `OBSERVER` | Точное соответствие ожиданиям | **Passed** |
| **UT-15** | `TaskService.filter_tasks` | Точная выборка по `priority=CRITICAL` и `assignee_id="dev_2"` | Вернулись `[TP-101]` и `[TP-102]` соответственно | **Passed** |
| **UT-16** | `calculate_task_progress` (5 прогонов) | `0.0%` (`0`, `-10`), `50.0%` (`60/120`), `100.0%` (`180/120`) | Все 5 параметризованных прогонов совпали | **Passed** |
| **UT-17** | `calculate_user_total_hours` | Суммирование минут с округлением (`2.25`, `1.0`, `0.0`) | Получены `2.25`, `1.0`, `0.0` | **Passed** |
| **UT-18** | `calculate_sprint_burndown` | Нули для `[]`, границы `0.0`/`10000.0` ок, `-0.1`/`10000.1` -> `ValidationError` | Нули и границы точны; выходы отклонены | **Passed** |
| **UT-19** | `TimeTrackingService.log_work` | Блокировка роли `OBSERVER` через `PermissionDeniedError` | Выброшен `PermissionDeniedError` | **Passed** |
| **UT-20** | `get_worklogs_by_task`, `get_worklogs_by_user` | Фильтрация записей Worklog на границах `1` и `1440` минут | Выборка по задаче, сотруднику и пустой ID точны | **Passed** |
