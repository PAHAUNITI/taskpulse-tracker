"""
REST API роутер программного комплекса «TaskPulse».
Каждый обработчик оформлен как независимая функция поверх request.app.state.
"""

import threading
from typing import Any, Callable, Dict

from fastapi import APIRouter, Request, Response

from src.domain.contracts import TaskPriority, TaskStatus, TaskType
from src.domain.exceptions import ValidationError
from src.infrastructure.seed import seed_demo_workspace
from src.server.api.schemas import (
    AssignTaskRequest,
    CreateTaskRequest,
    LoginRequest,
    LogWorkRequest,
    MoveStatusRequest,
    SwitchUserRequest,
    WipLimitsRequest,
    build_workspace_state,
    parse_enum,
    parse_hours,
    parse_strict_int,
    serialize_task,
    serialize_user,
    serialize_worklog,
)

SESSION_COOKIE_NAME = "taskpulse_session"

router = APIRouter(prefix="/api", tags=["TaskPulse API"])


def _run_locked(request: Request, fn: Callable[[Any], Dict[str, Any]]) -> Dict[str, Any]:
    lock: threading.RLock = request.app.state.lock
    facade = request.app.state.facade
    with lock:
        return fn(facade)


def _set_session_cookie(response: Response, app: Any, token: str) -> None:
    is_prod = app.config.environment.lower() == "production"
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=is_prod,
        max_age=app.config.jwt_expiry_minutes * 60,
    )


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


@router.get("/state")
def get_state(request: Request) -> Dict[str, Any]:
    return _run_locked(request, build_workspace_state)


@router.post("/auth/login")
def login(request: Request, body: LoginRequest, response: Response) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        session = facade.login(body.username, body.password)
        if facade._storage is not None:
            facade._storage.set_setting("current_user_id", session.user_id)
        _set_session_cookie(response, facade, session.token)
        user = facade.current_user
        return {
            "ok": True,
            "user": serialize_user(user) if user else None,
            "state": build_workspace_state(facade),
        }

    return _run_locked(request, action)


@router.post("/auth/switch")
def switch_user(request: Request, body: SwitchUserRequest, response: Response) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        session = facade.switch_user_session(body.userId)
        _set_session_cookie(response, facade, session.token)
        user = facade.current_user
        return {
            "ok": True,
            "user": serialize_user(user) if user else None,
            "state": build_workspace_state(facade),
        }

    return _run_locked(request, action)


@router.post("/tasks")
def create_task(request: Request, body: CreateTaskRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        try:
            t_type = parse_enum(TaskType, body.taskType, "taskType")
            prio = parse_enum(TaskPriority, body.priority, "priority")
            est_hours = parse_hours(body.estimatedHours)
        except ValueError as err:
            raise ValidationError(str(err)) from err

        task = facade.create_ticket(
            "prj_main",
            body.title,
            body.description,
            priority=prio,
            task_type=t_type,
            estimated_hours=est_hours,
        )
        if body.assigneeId:
            task = facade.assign_ticket(task.id, body.assigneeId)
        facade.record_audit("INFO", f"Task created: {task.issue_key} ({task.priority.value})")
        return {"ok": True, "task": serialize_task(task), "state": build_workspace_state(facade)}

    return _run_locked(request, action)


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
            "state": build_workspace_state(facade),
        }

    return _run_locked(request, action)


@router.patch("/tasks/{task_id}/assignee")
def assign_task(request: Request, task_id: str, body: AssignTaskRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        clean_assignee = body.assigneeId.strip() if body.assigneeId else None
        updated = facade.assign_ticket(task_id, clean_assignee or None)
        facade.record_audit(
            "INFO", f"Assigned {updated.issue_key} -> {clean_assignee or 'unassigned'}"
        )
        return {"ok": True, "task": serialize_task(updated), "state": build_workspace_state(facade)}

    return _run_locked(request, action)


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
            "state": build_workspace_state(facade),
        }

    return _run_locked(request, action)


@router.post("/tasks/restore")
def restore_deleted_task(request: Request) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        restored = facade.restore_deleted_ticket()
        return {
            "ok": restored is not None,
            "task": serialize_task(restored) if restored else None,
            "state": build_workspace_state(facade),
        }

    return _run_locked(request, action)


@router.delete("/tasks/{task_id}")
def delete_task(request: Request, task_id: str) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        removed = facade.delete_ticket(task_id)
        return {
            "ok": True,
            "task": serialize_task(removed),
            "state": build_workspace_state(facade),
        }

    return _run_locked(request, action)


@router.put("/settings/wip")
def update_wip_limits(request: Request, body: WipLimitsRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        try:
            in_prog = parse_strict_int(body.inProgressLimit, "inProgressLimit")
            review = parse_strict_int(body.codeReviewLimit, "codeReviewLimit")
        except (ValueError, TypeError) as err:
            raise ValidationError("WIP-лимиты должны быть целыми числами.") from err
        facade.set_wip_limits(in_prog, review)
        return {"ok": True, "state": build_workspace_state(facade)}

    return _run_locked(request, action)


@router.post("/demo/reset")
def reset_demo(request: Request) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        seed_demo_workspace(facade, force=True)
        return {"ok": True, "state": build_workspace_state(facade)}

    return _run_locked(request, action)
