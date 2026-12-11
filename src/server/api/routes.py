"""
Основной REST API роутер программного комплекса «TaskPulse»:
состояние рабочего пространства, аутентификация/регистрация, управление ролями,
Kanban-операции над задачами, WIP-лимиты и демо-сброс.
"""

import uuid
from typing import Any, Dict

from fastapi import APIRouter, Request, Response

from src.domain.contracts import TaskPriority, TaskStatus, TaskType, UserRole
from src.domain.exceptions import (
    AuthenticationError,
    PermissionDeniedError,
    ValidationError,
)
from src.infrastructure.seed import seed_demo_workspace
from src.server.api.context import (
    emit_realtime,
    resolve_request_session,
    run_locked_for_request,
    set_logged_out_cookie,
    set_session_cookie,
)
from src.server.api.schemas import (
    AssignTaskRequest,
    CreateTaskRequest,
    LoginRequest,
    LogWorkRequest,
    MoveStatusRequest,
    RegisterRequest,
    SwitchUserRequest,
    UpdateRoleRequest,
    WipLimitsRequest,
    build_workspace_state,
    parse_enum,
    parse_hours,
    parse_strict_int,
    serialize_task,
    serialize_user,
    serialize_worklog,
)

router = APIRouter(prefix="/api", tags=["TaskPulse Core API"])


def _online_ids(request: Request) -> list[str]:
    hub = getattr(request.app.state, "realtime", None)
    return hub.online_user_ids() if hub is not None else []


def _snapshot(request: Request, facade: Any) -> Dict[str, Any]:
    return build_workspace_state(facade, online_ids=_online_ids(request))


@router.get("/health")
def healthcheck(request: Request) -> Dict[str, Any]:
    facade = request.app.state.facade
    db_name = getattr(getattr(facade, "_storage", None), "db_path", ":memory:")
    return {
        "status": "ok",
        "app": facade.config.app_name,
        "version": facade.config.app_version,
        "db": db_name,
    }


@router.get("/auth/me")
def get_auth_status(request: Request) -> Dict[str, Any]:
    """Публичная точка проверки сессии и доступности регистрации/демо-входа."""
    lock = request.app.state.lock
    facade = request.app.state.facade
    with lock:
        user, _ = resolve_request_session(request, facade)
        has_users = bool(facade.auth_service.list_users())
    return {
        "authenticated": user is not None,
        "user": serialize_user(user) if user else None,
        "hasUsers": has_users,
        "features": {
            "allowDemoSwitch": facade.config.allow_demo_switch,
            "publicRegister": facade.config.public_register,
            "environment": facade.config.environment,
            "maxUploadMb": facade.config.max_upload_mb,
        },
    }


@router.get("/state")
def get_state(request: Request) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        if not facade.config.allow_demo_switch and facade.current_user is None:
            raise AuthenticationError("Требуется авторизация для доступа к доске.")
        return _snapshot(request, facade)

    return run_locked_for_request(request, action, require_auth=False)


@router.post("/auth/register")
def register_user(
    request: Request, body: RegisterRequest, response: Response
) -> Dict[str, Any]:
    """Регистрирует нового пользователя. Первый пользователь в пустой БД получает ADMIN."""
    lock = request.app.state.lock
    facade = request.app.state.facade
    with lock:
        is_first_user = len(facade.auth_service.list_users()) == 0
        if not is_first_user and not facade.config.public_register:
            user_ctx, _ = resolve_request_session(request, facade)
            if not user_ctx or user_ctx.role not in (UserRole.ADMINISTRATOR, UserRole.TEAM_LEAD):
                raise PermissionDeniedError("Публичная регистрация отключена администратором.")

        assigned_role = UserRole.ADMINISTRATOR if is_first_user else UserRole.DEVELOPER
        uid = f"usr_{uuid.uuid4().hex[:8]}"
        new_user = facade.register_user(
            username=body.username,
            email=body.email,
            password=body.password,
            role=assigned_role,
            user_id=uid,
            full_name=body.fullName or body.username,
        )
        session = facade.auth_service.issue_session_for_user_id(
            new_user.id, expiry_minutes=facade.config.jwt_expiry_minutes
        )
        _set_ok_session(response, facade, session.token, request)
        facade.record_audit("INFO", f"User registered: {new_user.username} ({assigned_role.value})")
        with facade.use_session(new_user, session):
            if facade.collab is not None:
                facade.collab.ensure_default_sprint()
            state = _snapshot(request, facade)
    emit_realtime(request, "team_updated", {"userId": new_user.id})
    return {"ok": True, "user": serialize_user(new_user), "state": state}


def _set_ok_session(response: Response, facade: Any, token: str, request: Request) -> None:
    set_session_cookie(response, facade, token, request=request)


@router.post("/auth/login")
def login(request: Request, body: LoginRequest, response: Response) -> Dict[str, Any]:
    lock = request.app.state.lock
    facade = request.app.state.facade
    with lock:
        session = facade.auth_service.authenticate(
            body.username,
            body.password,
            expiry_minutes=facade.config.jwt_expiry_minutes,
        )
        user = facade.auth_service.get_user(session.user_id)
        if facade.config.allow_demo_switch and facade._storage is not None:
            facade._storage.set_setting("current_user_id", session.user_id)
        set_session_cookie(response, facade, session.token, request=request)
        with facade.use_session(user, session):
            facade.record_audit("INFO", f"User logged in: {user.username} ({user.role.value})")
            state = _snapshot(request, facade)
    return {"ok": True, "user": serialize_user(user), "state": state}


@router.post("/auth/logout")
def logout(request: Request, response: Response) -> Dict[str, Any]:
    lock = request.app.state.lock
    facade = request.app.state.facade
    with lock:
        user, session = resolve_request_session(request, facade)
        if session is not None:
            facade.auth_service.revoke_session(session.token)
        if user is not None:
            facade.record_audit("INFO", f"User logged out: {user.username}")
    set_logged_out_cookie(response, facade, request=request)
    return {"ok": True}


@router.post("/auth/switch")
def switch_user(request: Request, body: SwitchUserRequest, response: Response) -> Dict[str, Any]:
    lock = request.app.state.lock
    facade = request.app.state.facade
    with lock:
        if not facade.config.allow_demo_switch:
            raise PermissionDeniedError("Быстрая смена демо-профиля отключена в production-режиме.")
        session = facade.switch_user_session(body.userId)
        set_session_cookie(response, facade, session.token, request=request)
        user = facade.auth_service.get_user(session.user_id)
        with facade.use_session(user, session):
            state = _snapshot(request, facade)
    return {"ok": True, "user": serialize_user(user), "state": state}


@router.patch("/auth/users/{user_id}/role")
def update_role(request: Request, user_id: str, body: UpdateRoleRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        try:
            new_role = parse_enum(UserRole, body.role, "role")
        except ValueError as err:
            raise ValidationError(str(err)) from err
        updated = facade.update_user_role(user_id, new_role)
        return {
            "ok": True,
            "user": serialize_user(updated),
            "state": _snapshot(request, facade),
        }

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="team_updated"
    )


@router.post("/tasks")
def create_task(request: Request, body: CreateTaskRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        try:
            t_type = parse_enum(TaskType, body.taskType, "taskType")
            prio = parse_enum(TaskPriority, body.priority, "priority")
            est_hours = parse_hours(body.estimatedHours)
        except ValueError as err:
            raise ValidationError(str(err)) from err

        target_sprint = body.sprintId
        if not target_sprint and facade.collab is not None:
            target_sprint = facade.collab.ensure_default_sprint()["id"]

        task = facade.create_ticket(
            "prj_main",
            body.title,
            body.description,
            priority=prio,
            task_type=t_type,
            estimated_hours=est_hours,
            sprint_id=target_sprint,
        )
        if body.assigneeId:
            task = facade.assign_ticket(task.id, body.assigneeId)
        facade.record_audit("INFO", f"Task created: {task.issue_key} ({task.priority.value})")
        return {"ok": True, "task": serialize_task(task), "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


@router.patch("/tasks/{task_id}/status")
def move_status(request: Request, task_id: str, body: MoveStatusRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        try:
            target = parse_enum(TaskStatus, body.status, "status")
        except ValueError as err:
            raise ValidationError(str(err)) from err

        before = facade.task_service.find_task(task_id)
        updated = facade.move_ticket(before.id, target)
        unchanged = before.status == updated.status
        if not unchanged:
            actor = facade.current_user.username if facade.current_user else "system"
            facade.record_audit(
                "INFO",
                f"Transition {updated.issue_key}: {before.status.value} -> "
                f"{updated.status.value} by {actor}",
            )
        return {
            "ok": True,
            "unchanged": unchanged,
            "task": serialize_task(updated),
            "state": _snapshot(request, facade),
        }

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


@router.patch("/tasks/{task_id}/assignee")
def assign_task(request: Request, task_id: str, body: AssignTaskRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        clean_assignee = body.assigneeId.strip() if body.assigneeId else None
        updated = facade.assign_ticket(task_id, clean_assignee or None)
        facade.record_audit(
            "INFO", f"Assigned {updated.issue_key} -> {clean_assignee or 'unassigned'}"
        )
        return {"ok": True, "task": serialize_task(updated), "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


@router.post("/tasks/{task_id}/worklogs")
def log_work(request: Request, task_id: str, body: LogWorkRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        try:
            minutes = parse_strict_int(body.durationMinutes, "durationMinutes")
        except (ValueError, TypeError) as err:
            raise ValidationError(
                "Длительность должна быть целым числом от 1 до 1440 мин."
            ) from err

        wl = facade.log_spent_time(task_id, minutes, body.comment or "")
        updated = facade.task_service.find_task(task_id)
        facade.record_audit("INFO", f"Worklog +{minutes}m on {updated.issue_key}")
        return {
            "ok": True,
            "task": serialize_task(updated),
            "worklog": serialize_worklog(wl),
            "state": _snapshot(request, facade),
        }

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


@router.post("/tasks/restore")
def restore_deleted_task(request: Request) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        restored = facade.restore_deleted_ticket()
        return {
            "ok": restored is not None,
            "task": serialize_task(restored) if restored else None,
            "state": _snapshot(request, facade),
        }

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


@router.delete("/tasks/{task_id}")
def delete_task(request: Request, task_id: str) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        removed = facade.delete_ticket(task_id)
        return {
            "ok": True,
            "task": serialize_task(removed),
            "state": _snapshot(request, facade),
        }

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


@router.put("/settings/wip")
def update_wip_limits(request: Request, body: WipLimitsRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        try:
            in_prog = parse_strict_int(body.inProgressLimit, "inProgressLimit")
            review = parse_strict_int(body.codeReviewLimit, "codeReviewLimit")
        except (ValueError, TypeError) as err:
            raise ValidationError("WIP-лимиты должны быть целыми числами.") from err
        facade.set_wip_limits(in_prog, review)
        return {"ok": True, "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


@router.post("/demo/reset")
def reset_demo(request: Request, response: Response) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        if not facade.config.allow_demo_switch:
            raise PermissionDeniedError("Сброс демо-данных отключён в production-режиме.")
        seed_demo_workspace(facade, force=True)
        sess = facade.current_session
        if sess is not None:
            set_session_cookie(response, facade, sess.token, request=request)
        return {"ok": True, "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=False, realtime_event="board_updated"
    )
