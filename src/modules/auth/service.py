"""
Сервис аутентификации и авторизации пользователей (RBAC).
"""

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Set

from src.domain.contracts import User, UserRole
from src.domain.exceptions import (
    AuthenticationError,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)
from src.domain.validators import (
    require_non_empty_string,
    validate_email_address,
    validate_password_strength,
)
from src.infrastructure.logger import get_logger

from .security import hash_password, verify_password

logger = get_logger("auth")

MIN_USER_ID_LEN = 2
MAX_USER_ID_LEN = 64
MIN_USERNAME_LEN = 3
MAX_USERNAME_LEN = 50
DEFAULT_PBKDF2_ITERATIONS = 100_000
DEFAULT_SESSION_EXPIRY_MINUTES = 1440
SESSION_TOKEN_BYTES = 24


@dataclass(frozen=True)
class UserCredentials:
    id: str
    username: str
    email: str
    password_hash: str
    salt: str
    role: UserRole
    iterations: int = DEFAULT_PBKDF2_ITERATIONS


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

    def __init__(self, storage: Optional[Any] = None) -> None:
        self._storage = storage
        self._users: Dict[str, UserCredentials] = {}
        self._full_names: Dict[str, str] = {}
        self._sessions: Dict[str, AuthSession] = {}
        if self._storage is not None:
            self.reload_from_storage()

    def reload_from_storage(self) -> None:
        """Загружает пользователей из постоянного хранилища SQLite."""
        self._users.clear()
        self._full_names.clear()
        if self._storage is None:
            return
        for creds, full_name in self._storage.load_users():
            self._users[creds.username] = creds
            self._full_names[creds.id] = full_name

    def _to_user(self, creds: UserCredentials) -> User:
        """Преобразует учетные данные в публичную доменную сущность User."""
        return User(
            id=creds.id,
            username=creds.username,
            full_name=self._full_names.get(creds.id) or creds.username.capitalize(),
            email=creds.email,
            role=creds.role,
        )

    def _ensure_unique_user(self, clean_username: str, clean_email: str) -> None:
        """Проверяет отсутствие конфликта уникальности логина и email."""
        if clean_username in self._users:
            logger.warning(
                "Registration conflict: duplicate username '%s'", clean_username
            )
            raise ConflictError(
                f"Пользователь с именем '{clean_username}' уже существует."
            )

        if any(creds.email == clean_email for creds in self._users.values()):
            logger.warning("Registration conflict: duplicate email '%s'", clean_email)
            raise ConflictError(
                f"Пользователь с email '{clean_email}' уже существует."
            )

    def register_user(
        self,
        user_id: str,
        username: str,
        email: str,
        password: str,
        role: UserRole = UserRole.DEVELOPER,
        iterations: int = DEFAULT_PBKDF2_ITERATIONS,
        full_name: Optional[str] = None,
    ) -> User:
        """Регистрирует пользователя с валидацией, нормализацией и хэшированием."""
        clean_id = require_non_empty_string(
            user_id,
            "ID пользователя",
            min_len=MIN_USER_ID_LEN,
            max_len=MAX_USER_ID_LEN,
        )
        clean_username = require_non_empty_string(
            username,
            "Имя пользователя",
            min_len=MIN_USERNAME_LEN,
            max_len=MAX_USERNAME_LEN,
        )
        clean_email = validate_email_address(email)
        valid_password = validate_password_strength(password)
        if not isinstance(role, UserRole):
            raise ValidationError("Некорректная роль пользователя.")

        self._ensure_unique_user(clean_username, clean_email)
        pwd_hash, salt = hash_password(valid_password, iterations=iterations)

        creds = UserCredentials(
            id=clean_id,
            username=clean_username,
            email=clean_email,
            password_hash=pwd_hash,
            salt=salt,
            role=role,
            iterations=iterations,
        )
        self._users[clean_username] = creds
        if full_name:
            self._full_names[clean_id] = full_name.strip()
        if self._storage is not None:
            self._storage.upsert_user(creds, self._full_names.get(clean_id))
        logger.info(
            "User registered: id=%s username=%s role=%s",
            clean_id,
            clean_username,
            role.value,
        )
        return self._to_user(creds)

    def authenticate(
        self,
        username: str,
        password: str,
        expiry_minutes: int = DEFAULT_SESSION_EXPIRY_MINUTES,
    ) -> AuthSession:
        """Проверяет учетные данные и генерирует сессионный токен."""
        clean_username = require_non_empty_string(
            username, "Логин", min_len=1, max_len=MAX_USERNAME_LEN
        )
        if not isinstance(password, str) or not password.strip():
            raise ValidationError("Пароль не может быть пустым.")

        creds = self._users.get(clean_username)
        if not creds:
            logger.warning("Authentication failed: unknown user '%s'", clean_username)
            raise AuthenticationError("Пользователь с указанным логином не найден.")

        if not verify_password(
            password, creds.password_hash, creds.salt, iterations=creds.iterations
        ):
            logger.warning(
                "Authentication failed: wrong password for '%s'", clean_username
            )
            raise AuthenticationError("Неверный пароль пользователя.")

        token = secrets.token_hex(SESSION_TOKEN_BYTES)
        now = datetime.now(timezone.utc)
        session = AuthSession(
            token=token,
            user_id=creds.id,
            username=creds.username,
            role=creds.role,
            created_at=now.isoformat(),
            expires_at=now + timedelta(minutes=expiry_minutes),
        )
        self._sessions[token] = session
        logger.info("User authenticated: username=%s role=%s", creds.username, creds.role.value)
        logger.debug("Session created for user_id=%s ttl_min=%s", creds.id, expiry_minutes)
        return session

    def is_session_valid(self, token: str) -> bool:
        """Проверяет существование и актуальность срока действия токена сессии."""
        if not isinstance(token, str) or not token:
            return False
        session = self._sessions.get(token)
        if not session:
            return False
        return datetime.now(timezone.utc) < session.expires_at

    def get_user(self, user_id: str) -> User:
        """Возвращает иммутабельный объект пользователя по user_id."""
        clean_id = require_non_empty_string(user_id, "ID пользователя", min_len=1, max_len=64)
        for creds in self._users.values():
            if creds.id == clean_id:
                return self._to_user(creds)
        raise NotFoundError(f"Пользователь с идентификатором '{clean_id}' не найден.")

    def list_users(self) -> List[User]:
        """Возвращает список всех зарегистрированных пользователей (без секретов)."""
        return [self._to_user(creds) for creds in self._users.values()]

    def issue_session_for_user_id(
        self, user_id: str, expiry_minutes: int = DEFAULT_SESSION_EXPIRY_MINUTES
    ) -> AuthSession:
        """Создает сессию безопасности по проверенному идентификатору пользователя."""
        user = self.get_user(user_id)
        token = secrets.token_hex(SESSION_TOKEN_BYTES)
        now = datetime.now(timezone.utc)
        session = AuthSession(
            token=token,
            user_id=user.id,
            username=user.username,
            role=user.role,
            created_at=now.isoformat(),
            expires_at=now + timedelta(minutes=expiry_minutes),
        )
        self._sessions[token] = session
        return session

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Возвращает иммутабельный объект пользователя по логину."""
        if not isinstance(username, str) or not username.strip():
            return None
        creds = self._users.get(username.strip())
        return self._to_user(creds) if creds else None

    def verify_role_access(self, role: UserRole, allowed_roles: Set[UserRole]) -> None:
        """Проверяет соответствие роли запрашиваемому уровню доступа."""
        if role not in allowed_roles:
            allowed_names = [r.value for r in allowed_roles]
            logger.warning(
                "Access denied: role=%s required=%s", role.value, allowed_names
            )
            raise PermissionDeniedError(
                f"Доступ запрещен для роли {role.value}. "
                f"Требуется одна из: {allowed_names}"
            )
