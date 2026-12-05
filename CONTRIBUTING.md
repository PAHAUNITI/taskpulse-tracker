# Руководство по участию в разработке TaskPulse

Спасибо за интерес к развитию **TaskPulse**! Чтобы кодовая база оставалась предсказуемой, быстрой и безопасной, пожалуйста, следуйте правилам ниже.

## Требования к окружению

- Python `3.11` / `3.12+`
- Зависимости разработки:
  ```bash
  pip install -r requirements-dev.txt
  ```

## Стандарты кодирования и архитектуры

1. Изучите [docs/CODING_STANDARDS.md](docs/CODING_STANDARDS.md) перед внесением изменений.
2. Доменные модели (`src/domain/contracts.py`) остаются строго иммутабельными (`@dataclass(frozen=True)`, обновления через `dataclasses.replace`).
3. Максимальная длина строки — `100` символов, проверка типов и стиля выполняется через `Ruff`.
4. Запрещено логировать пароли, токены и секреты — для фильтрации используется `SensitiveDataFilter` в `src/infrastructure/logger.py`.

## Обязательные локальные проверки перед Pull Request

```bash
ruff check src/ tests/ config/
pytest -v --cov=src --cov-branch --cov-report=term-missing
python -m src.main --demo
```

## Поток веток и коммитов

- Для новых возможностей создавайте ветку `feature/<краткое-описание>` от актуального `main`.
- Для исправления дефектов — `fix/<краткое-описание>`.
- Для аудитов и документации — `docs/<краткое-описание>` или `refactor/<краткое-описание>`.
- Сообщения коммитов оформляйте по стилю Conventional Commits (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`).
