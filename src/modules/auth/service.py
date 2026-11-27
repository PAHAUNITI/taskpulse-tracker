"""
Сервис аутентификации и авторизации пользователей (RBAC).
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional, Set
import secrets
from src.domain.contracts import User, UserRole
from src.domain.exceptions import AuthenticationError, PermissionDeniedError, ValidationError
from .security import hash_password, verify_password, validate_email_format


@dataclass(frozen=True)
class UserCredentials:
    id: str
    username: str
    email: str
    password_hash: str
    salt: str
    role: UserRole
    iterations: int = 100000


@dataclass(frozen=True)
class AuthSession:
    token: str
    user_id: str
    username: str
    role: UserRole
    created_at: str
    expires_at: datetime


class AuthService:
    """Сервис управления пользователями и сессиями аутентификации."""

    def __init__(self) -> None:
        # Хранилище учетных записей в памяти (иммутабельный доступ)
        self._users: Dict[str, UserCredentials] = {}
        self._sessions: Dict[str, AuthSession] = {}

    @staticmethod
    def _to_user(creds: UserCredentials) -> User:
        """Преобразует учетные данные в публичную доменную сущность User."""
        return User(
            id=creds.id,
            username=creds.username,
            full_name=creds.username.capitalize(),
            email=creds.email,
            role=creds.role,
        )

    def register_user(
        self,
        user_id: str,
        username: str,
        email: str,
        password: str,
        role: UserRole = UserRole.DEVELOPER,
        iterations: int = 100000,
    ) -> User:
        """Регистрирует нового пользователя с хэшированием пароля."""
        if not username or len(username.strip()) < 3:
            raise ValidationError("Имя пользователя должно содержать не менее 3 символов.")

        if not validate_email_format(email):
            raise ValidationError(f"Некорректный адрес электронной почты: {email}")

        if username in self._users:
            raise ValidationError(f"Пользователь с именем '{username}' уже существует.")

        try:
            pwd_hash, salt = hash_password(password, iterations=iterations)
        except ValueError as err:
            raise ValidationError(str(err)) from err

        creds = UserCredentials(
            id=user_id,
            username=username,
            email=email,
            password_hash=pwd_hash,
            salt=salt,
            role=role,
            iterations=iterations,
        )
        self._users[username] = creds
        return self._to_user(creds)

    def authenticate(self, username: str, password: str, expiry_minutes: int = 1440) -> AuthSession:
        """Проверяет учетные данные и генерирует сессионный токен."""
        creds = self._users.get(username)
        if not creds:
            raise AuthenticationError("Пользователь с указанным логином не найден.")

        if not verify_password(password, creds.password_hash, creds.salt, iterations=creds.iterations):
            raise AuthenticationError("Неверный пароль пользователя.")

        token = secrets.token_hex(24)
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(minutes=expiry_minutes)

        session = AuthSession(
            token=token,
            user_id=creds.id,
            username=creds.username,
            role=creds.role,
            created_at=now.isoformat(),
            expires_at=expires_at,
        )
        self._sessions[token] = session
        return session

    def is_session_valid(self, token: str) -> bool:
        """Проверяет существование и актуальность срока действия токена сессии."""
        session = self._sessions.get(token)
        if not session:
            return False
        return datetime.now(timezone.utc) < session.expires_at

    def get_user(self, user_id: str) -> User:
        """Возвращает иммутабельный объект пользователя по user_id."""
        for creds in self._users.values():
            if creds.id == user_id:
                return self._to_user(creds)
        raise ValidationError(f"Пользователь с идентификатором '{user_id}' не найден.")

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Возвращает иммутабельный объект пользователя по логину."""
        creds = self._users.get(username)
        if not creds:
            return None
        return self._to_user(creds)

    def verify_role_access(self, role: UserRole, allowed_roles: Set[UserRole]) -> None:
        """Проверяет соответствие роли запрашиваемому уровню доступа."""
        if role not in allowed_roles:
            raise PermissionDeniedError(
                f"Доступ запрещен для роли {role.value}. Требуется одна из: {[r.value for r in allowed_roles]}"
            )
