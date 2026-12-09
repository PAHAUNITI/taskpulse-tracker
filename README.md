# TaskPulse Web UI (Prototype)

Изолированный Zero-Build фронтенд-прототип для **TaskPulse Issue Tracker & Kanban**, спроектированный под раздачу из-под Python FastAPI на домашнем сервере.

## Запуск локально

```bash
python -m http.server 8080
```

После запуска открой в браузере `http://localhost:8080`.

## Что внутри

- **Дизайн-система Linear + VISIOO Dark UI (`styles/`):** правило 60-30-10 (`#0a0b0e` / `#12141a` / `#f4f4f5`), сетка `4/8pt`, 3 уровня контраста, тач-таргеты `>= 44×44 px`, закон контекстной оси кнопок (Primary слева в формах, справа в модалках).
- **Интерактивное ядро в браузере (`js/contracts.js`, `js/store.js`):**
  - 5 колонок Kanban с HTML5 Drag-and-Drop, подсветкой допустимых переходов и жёстким контролем WIP-лимитов (`IN_PROGRESS = 3`, `CODE_REVIEW = 2`).
  - Создание задач (`TP-107+`), поиск и фильтрация без потери фокуса, учёт времени (`Worklog`) с пересчётом прогресса, мягкое удаление через Undo-toast.
  - Переключение ролей RBAC (`Team Lead`, `Developer`, `Administrator`, `Observer` в режиме только чтения).
  - График сгорания спринта `Burndown` на `<canvas>`, табель `Timesheet`, настройка WIP и журнал аудита.
