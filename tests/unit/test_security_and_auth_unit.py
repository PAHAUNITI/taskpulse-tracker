"""
Модульные тесты (Unit Tests) подсистемы безопасности и сервиса аутентификации (День 10).
Проверяемые единицы: hash_password, verify_password, validate_email_format, AuthService.
"""

import pytest

from src.domain.contracts import UserRole
from src.domain.exceptions import (
    AuthenticationError,
    PermissionDeniedError,
    ValidationError,
)
from src.modules.auth.security import hash_password, validate_email_format, verify_password
from src.modules.auth.service import AuthService


class TestSecurityCryptoUnit:
    """Модульные тесты криптографических утилит (auth/security.py)."""

    def test_hash_password_valid_boundaries_and_unique_salt(self):
        """UT-01: Корректное хэширование паролей граничной длины (6 и 128 символов)."""
        min_pwd = "a1b2c3"
        max_pwd = "X" * 128
        h1, s1 = hash_password(min_pwd, iterations=1000)
        _h2, s2 = hash_password(min_pwd, iterations=1000)
        h_max, s_max = hash_password(max_pwd, iterations=1000)

        assert len(h1) == 64 and len(s1) == 32
        assert s1 != s2
        assert verify_password(min_pwd, h1, s1, iterations=1000) is True
        assert verify_password(max_pwd, h_max, s_max, iterations=1000) is True

    @pytest.mark.parametrize("bad_pwd", ["", "      ", 123456, "12345", "Y" * 129])
    def test_hash_password_rejects_invalid_and_boundary_lengths(self, bad_pwd):
        """UT-02: Отклонение нестроковых, пробельных и невалидных по длине паролей (ValueError)."""
        with pytest.raises(ValueError):
            hash_password(bad_pwd, iterations=1000)  # type: ignore[arg-type]

    def test_verify_password_wrong_and_corrupted_hex(self):
        """UT-03: Проверка неверного пароля и устойчивость к битой hex-соли."""
        pwd_hash, salt = hash_password("CorrectPass1", iterations=1000)
        assert verify_password("WrongPass1", pwd_hash, salt, iterations=1000) is False
        assert verify_password("CorrectPass1", pwd_hash, "not_hex_salt!", iterations=1000) is False

    def test_validate_email_format_branches(self):
        """UT-04: Прямой вызов validate_email_format для валидных и пустых/невалидных значений."""
        assert validate_email_format("  dev@taskpulse.io  ") is True
        assert validate_email_format("") is False
        assert validate_email_format("   ") is False
        assert validate_email_format("broken-email") is False
        assert validate_email_format(None) is False  # type: ignore[arg-type]


class TestAuthServiceUnit:
    """Модульные тесты методов AuthService (auth/service.py)."""

    def test_register_rejects_invalid_role_enum(self):
        """UT-05: Отказ регистрации при передаче некорректного типа роли."""
        svc = AuthService()
        with pytest.raises(ValidationError, match="роль"):
            svc.register_user("u_1", "dev_role", "role@tp.io", "Valid123", role="ADMIN")  # type: ignore[arg-type]

    def test_authenticate_rejects_empty_password_and_unknown_user(self):
        """UT-06: Пустой пароль -> ValidationError; неизвестный логин -> AuthenticationError."""
        svc = AuthService()
        with pytest.raises(ValidationError, match="пустым"):
            svc.authenticate("anyone", "   ")
        with pytest.raises(AuthenticationError, match="не найден"):
            svc.authenticate("missing_user", "Valid123")

    def test_session_validity_and_user_lookup_helpers(self):
        """UT-07: Проверка is_session_valid на пустом/неизвестном токене и get_user_by_username."""
        svc = AuthService()
        svc.register_user("u_2", "kate_dev", "kate@tp.io", "KatePass1", iterations=1000)
        session = svc.authenticate("kate_dev", "KatePass1", expiry_minutes=30)

        assert svc.is_session_valid(session.token) is True
        assert svc.is_session_valid("") is False
        assert svc.is_session_valid("unknown_token") is False

        found = svc.get_user_by_username("  kate_dev  ")
        assert found is not None and found.username == "kate_dev"
        assert svc.get_user_by_username("   ") is None
        assert svc.get_user_by_username("nobody") is None

    def test_verify_role_access_allowed_and_denied(self):
        """UT-08: Разрешение и блокировка доступа через verify_role_access (RBAC)."""
        svc = AuthService()
        svc.verify_role_access(UserRole.TEAM_LEAD, {UserRole.TEAM_LEAD, UserRole.ADMINISTRATOR})
        with pytest.raises(PermissionDeniedError, match="Доступ запрещен"):
            svc.verify_role_access(UserRole.DEVELOPER, {UserRole.ADMINISTRATOR})
