"""
Регрессионные тесты по итогам ручного тестирования и исправления дефектов (День 9).
Покрывают BUG-005 (EOF/Interrupt в CLI), BUG-006 (запятая в оценке),
BUG-007 (перевод в текущий статус без ложного подтверждения), BUG-008 (строгая проверка email).
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from src.domain.exceptions import ValidationError
from src.domain.validators import validate_email_address

ROOT_DIR = Path(__file__).resolve().parents[1]


def _run_interactive(stdin_text: str):
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT_DIR)
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, "-m", "src.main", "--interactive"],
        input=stdin_text,
        cwd=str(ROOT_DIR),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=15,
    )


class TestManualTestingFixesDay9:
    """Регрессионные проверки дефектов BUG-005..BUG-008."""

    def test_bug_005_cli_graceful_exit_on_eof(self):
        """BUG-005: Внезапное закрытие потока ввода (EOF) завершает CLI штатно с кодом 0."""
        res = _run_interactive("1\n")
        assert res.returncode == 0
        assert "Traceback" not in res.stderr
        assert "КРИТИЧЕСКАЯ ОШИБКА" not in res.stdout
        assert "До свидания!" in res.stdout

    def test_bug_006_cli_accepts_decimal_comma_hours(self):
        """BUG-006: Ввод оценки трудоемкости через запятую ('2,5') корректно создаёт задачу."""
        res = _run_interactive("2\nТест с запятой\n\n2,5\n1\n0\n")
        assert res.returncode == 0
        assert "[+] Задача создана: [TP-101] Тест с запятой" in res.stdout
        assert "(2.5ч)" in res.stdout

    def test_bug_007_cli_reports_same_status_without_false_update(self):
        """BUG-007: Перевод в текущий статус выводит уведомление без 'обновлен'."""
        res = _run_interactive("2\nТест статуса\n\n2\n3\nTP-101\n1\n0\n")
        assert res.returncode == 0
        assert "[i] Задача [TP-101] уже находится в статусе BACKLOG." in res.stdout
        assert "обновлен: BACKLOG" not in res.stdout

    def test_bug_008_strict_email_validation_rejects_double_dots_and_dashes(self):
        """BUG-008: Валидатор отклоняет '..' и граничные '-' в email."""
        assert validate_email_address("  Elena.Dev@TaskPulse.IO  ") == "elena.dev@taskpulse.io"
        assert validate_email_address("u@test.local") == "u@test.local"

        for bad_email in (
            "user..test@mail.ru",
            "-bad@mail.ru",
            "bad.@mail.ru",
            "bad@-mail.ru",
            "bad@.mail.ru",
            "user@mail..ru",
        ):
            with pytest.raises(ValidationError):
                validate_email_address(bad_email)

    def test_bug_009_board_rounding_and_zero_wip_config(self, tmp_path):
        """BUG-009: Округление часов (0.02ч) на доске и нулевой лимит CODE_REVIEW."""
        from config.settings import AppConfig
        from src.app import TaskPulseApp
        from src.domain.contracts import TaskStatus

        res = _run_interactive("2\nМинимальная оценка\n\n0.02\n1\n0\n")
        assert res.returncode == 0
        assert "(0.02ч)" in res.stdout
        assert "(0.0166667ч)" not in res.stdout

        log_path = str(tmp_path / "wip0.log")
        app = TaskPulseApp(
            config=AppConfig(wip_limit_default=0, log_file=log_path, password_salt_rounds=1000),
            log_file=log_path,
        )
        try:
            assert app.task_service._wip_limits[TaskStatus.IN_PROGRESS] == 0
            assert app.task_service._wip_limits[TaskStatus.CODE_REVIEW] == 0
        finally:
            app.shutdown()

    def test_day12_cli_ux_task_and_transition_hints(self):
        """День 12 (R-01): в 3.Статус и 4.Время выводятся доступные ключи и допустимые переходы."""
        empty_res = _run_interactive("3\nTP-404\n2\n0\n")
        assert empty_res.returncode == 0
        assert "Доступные задачи: нет" in empty_res.stdout

        guided_res = _run_interactive("2\nМетрика UX\n\n2\n3\nTP-101\n2\n4\nTP-101\n30\nОк\n0\n")
        assert guided_res.returncode == 0
        assert "Доступные задачи: TP-101 [BACKLOG]" in guided_res.stdout
        assert "Текущий статус: BACKLOG | Допустимые переходы: TODO" in guided_res.stdout
        assert "Доступные задачи: TP-101 [TODO]" in guided_res.stdout
