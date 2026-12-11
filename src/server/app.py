"""
Конфигуратор FastAPI веб-приложения «TaskPulse».
Объединяет TaskPulseApp, SQLiteStorage, REST API роутеры, WebSocket-шину,
заголовки безопасности и раздачу Web UI.
"""

import asyncio
import threading
from contextlib import asynccontextmanager
from dataclasses import replace
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from config.settings import AppConfig, load_config
from src.app import TaskPulseApp
from src.domain.exceptions import (
    AuthenticationError,
    BusinessRuleError,
    DomainError,
    NotFoundError,
    PermissionDeniedError,
    StorageError,
    ValidationError,
)
from src.infrastructure.database import SQLiteStorage
from src.infrastructure.seed import seed_demo_workspace
from src.server.api.collab_routes import collab_router
from src.server.api.context import LOGGED_OUT_MARKER, SESSION_COOKIE_NAME
from src.server.api.routes import router as api_router
from src.server.realtime import RealtimeHub

WEB_DIR = Path(__file__).resolve().parent / "web"
WS_POLICY_CLOSE_CODE = 1008

_DOMAIN_STATUS_MAP = {
    ValidationError: status.HTTP_400_BAD_REQUEST,
    AuthenticationError: status.HTTP_401_UNAUTHORIZED,
    PermissionDeniedError: status.HTTP_403_FORBIDDEN,
    NotFoundError: status.HTTP_404_NOT_FOUND,
    BusinessRuleError: status.HTTP_409_CONFLICT,
    StorageError: status.HTTP_500_INTERNAL_SERVER_ERROR,
}


def _resolve_http_status(err: DomainError) -> int:
    for exc_cls, http_code in _DOMAIN_STATUS_MAP.items():
        if isinstance(err, exc_cls):
            return http_code
    return status.HTTP_400_BAD_REQUEST


def _restore_or_init_session(facade: TaskPulseApp, storage: SQLiteStorage) -> None:
    if facade.config.seed_demo:
        seed_demo_workspace(facade, force=False)
    elif facade.collab is not None:
        facade.collab.ensure_default_sprint()

    if not facade.config.allow_demo_switch:
        return
    saved_uid = storage.get_setting("current_user_id")
    users = facade.auth_service.list_users()
    if not users:
        return
    target_uid = saved_uid if saved_uid and any(u.id == saved_uid for u in users) else users[0].id
    facade.switch_user_session(target_uid)


def _register_exception_handlers(web_app: FastAPI) -> None:
    @web_app.exception_handler(DomainError)
    async def domain_error_handler(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=_resolve_http_status(exc),
            content={
                "ok": False,
                "code": exc.error_code,
                "message": exc.user_message,
            },
        )

    @web_app.exception_handler(RequestValidationError)
    async def validation_error_handler(_: Request, __: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "ok": False,
                "code": "VALIDATION_ERROR",
                "message": "Некорректный формат данных или лишние поля в запросе.",
            },
        )


def _register_websocket(web_app: FastAPI) -> None:
    @web_app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket) -> None:
        lock = web_app.state.lock
        facade = web_app.state.facade
        hub: RealtimeHub = web_app.state.realtime
        with lock:
            token = websocket.cookies.get(SESSION_COOKIE_NAME)
            user = None
            if token and token != LOGGED_OUT_MARKER:
                resolved = facade.auth_service.resolve_session_user(token)
                if resolved:
                    user = resolved[0]
            elif token != LOGGED_OUT_MARKER and facade.config.allow_demo_switch:
                user = facade.current_user

        if user is None:
            await websocket.close(code=WS_POLICY_CLOSE_CODE)
            return

        await hub.connect(websocket, user.id)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            hub.disconnect(websocket)
        except Exception:
            hub.disconnect(websocket)


def _mount_static_ui(web_app: FastAPI) -> None:
    if not WEB_DIR.exists():
        return
    styles_dir = WEB_DIR / "styles"
    js_dir = WEB_DIR / "js"
    if styles_dir.exists():
        web_app.mount("/styles", StaticFiles(directory=str(styles_dir)), name="styles")
    if js_dir.exists():
        web_app.mount("/js", StaticFiles(directory=str(js_dir)), name="js")

    @web_app.get("/", include_in_schema=False)
    def serve_index() -> FileResponse:
        return FileResponse(str(WEB_DIR / "index.html"))


def _configure_cors(web_app: FastAPI, cfg: AppConfig) -> None:
    origins = [o.strip() for o in (cfg.allowed_origins or "").split(",") if o.strip()]
    if not origins:
        return
    web_app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Content-Type"],
    )


def create_web_app(
    config: Optional[AppConfig] = None,
    database_url: Optional[str] = None,
    *,
    seed_demo: Optional[bool] = None,
) -> FastAPI:
    """Создает и настраивает FastAPI-сервер поверх TaskPulseApp и SQLiteStorage."""
    cfg = config or load_config()
    if seed_demo is not None:
        cfg = replace(cfg, seed_demo=seed_demo)

    storage = SQLiteStorage(database_url or cfg.database_url)
    facade = TaskPulseApp(config=cfg, storage=storage)
    state_lock = threading.RLock()
    realtime_hub = RealtimeHub()
    _restore_or_init_session(facade, storage)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        realtime_hub.bind_loop(asyncio.get_running_loop())
        try:
            yield
        finally:
            facade.shutdown()

    web_app = FastAPI(
        title="TaskPulse Team Tracker & Collaboration API",
        version=cfg.app_version,
        lifespan=lifespan,
    )
    web_app.state.facade = facade
    web_app.state.storage = storage
    web_app.state.lock = state_lock
    web_app.state.realtime = realtime_hub

    _configure_cors(web_app, cfg)

    @web_app.middleware("http")
    async def security_headers_middleware(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        if request.url.path == "/" or request.url.path.startswith(("/api/", "/js/", "/styles/")):
            response.headers["Cache-Control"] = "no-store"
        return response

    _register_exception_handlers(web_app)
    web_app.include_router(api_router)
    web_app.include_router(collab_router)
    _register_websocket(web_app)
    _mount_static_ui(web_app)
    return web_app
