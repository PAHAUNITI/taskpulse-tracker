"""
Общий контекст HTTP-запросов TaskPulse API:
изоляция cookie-сессий на каждого пользователя и единый потокобезопасный RLock-раннер.
"""

import threading
from typing import Any, Callable, Dict, Optional, Set, Tuple

from fastapi import Request, Response

from src.domain.contracts import User
from src.domain.exceptions import AuthenticationError, StorageError
from src.infrastructure.collab_store import CollabStore
from src.modules.auth.service import AuthSession

SESSION_COOKIE_NAME = "taskpulse_session"
LOGGED_OUT_MARKER = "__logged_out__"


def _is_https_request(request: Optional[Request], app: Any) -> bool:
    if request is not None:
        return (
            request.url.scheme == "https"
            or request.headers.get("x-forwarded-proto", "").lower() == "https"
        )
    return app.config.environment.lower() == "production"


def set_session_cookie(
    response: Response, app: Any, token: str, request: Optional[Request] = None
) -> None:
    """Устанавливает защищенную HttpOnly/SameSite=Lax cookie для клиентской сессии."""
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=_is_https_request(request, app),
        path="/",
        max_age=app.config.jwt_expiry_minutes * 60,
    )


def set_logged_out_cookie(
    response: Response, app: Any, request: Optional[Request] = None
) -> None:
    """Помечает браузер как явно вышедший из системы."""
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=LOGGED_OUT_MARKER,
        httponly=True,
        samesite="lax",
        secure=_is_https_request(request, app),
        path="/",
        max_age=app.config.jwt_expiry_minutes * 60,
    )


def resolve_request_session(
    request: Request, facade: Any
) -> Tuple[Optional[User], Optional[AuthSession]]:
    """Определяет текущего пользователя по персональной cookie-сессии запроса."""
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if token == LOGGED_OUT_MARKER:
        return None, None
    if token:
        resolved = facade.auth_service.resolve_session_user(token)
        if resolved is not None:
            return resolved
        return None, None
    if facade.config.allow_demo_switch and facade.current_user is not None:
        return facade.current_user, facade.current_session
    return None, None


def get_collab_store(facade: Any) -> CollabStore:
    """Возвращает CollabStore и гарантирует наличие базового спринта."""
    collab: Optional[CollabStore] = getattr(facade, "collab", None)
    if collab is None:
        raise StorageError("Коллаборативное хранилище SQLite недоступно.")
    return collab


def emit_realtime(
    request: Request,
    event: str,
    data: Optional[Dict[str, Any]] = None,
    *,
    target_user_ids: Optional[Set[str]] = None,
) -> None:
    """Безопасно публикует событие в WebSocket-шину, если она подключена."""
    hub = getattr(request.app.state, "realtime", None)
    if hub is not None:
        hub.emit(event, data, target_user_ids=target_user_ids)


def run_locked_for_request(
    request: Request,
    fn: Callable[[Any], Dict[str, Any]],
    *,
    require_auth: bool = False,
    realtime_event: Optional[str] = None,
    target_user_ids: Optional[Set[str]] = None,
) -> Dict[str, Any]:
    """Выполняет операцию API под RLock в контексте сессии текущего HTTP-пользователя."""
    lock: threading.RLock = request.app.state.lock
    facade = request.app.state.facade
    with lock:
        user, session = resolve_request_session(request, facade)
        if require_auth and (user is None or session is None):
            raise AuthenticationError("Требуется авторизация для выполнения этого действия.")
        with facade.use_session(user, session):
            result = fn(facade)
    if realtime_event:
        emit_realtime(
            request,
            realtime_event,
            {"by": user.id if user else ""},
            target_user_ids=target_user_ids,
        )
    return result
