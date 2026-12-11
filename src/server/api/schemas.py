"""
Строгие DTO-схемы запросов и сериализаторы ответов для REST API (Contract-First).
Запрещают передачу лишних полей (Mass Assignment protection: extra='forbid').
"""

from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

from src.domain.contracts import Task, TaskStatus, User, Worklog


class _StrictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LoginRequest(_StrictRequest):
    username: str = Field(..., min_length=1, max_length=120)
    password: str = Field(..., min_length=1, max_length=128)


class RegisterRequest(_StrictRequest):
    username: str = Field(..., min_length=3, max_length=50)
    fullName: str = Field("", max_length=100)
    email: str = Field(..., min_length=5, max_length=120)
    password: str = Field(..., min_length=6, max_length=128)
    consentPd: bool = False


class UpdateRoleRequest(_StrictRequest):
    role: str = Field(..., min_length=1, max_length=32)


class SwitchUserRequest(_StrictRequest):
    userId: str = Field(..., min_length=1, max_length=64)


class CreateTaskRequest(_StrictRequest):
    title: str
    description: str = ""
    taskType: str = "FEATURE"
    priority: str = "MEDIUM"
    estimatedHours: Union[float, int, str] = 2.0
    assigneeId: Optional[str] = ""
    sprintId: Optional[str] = None


class MoveStatusRequest(_StrictRequest):
    status: str


class AssignTaskRequest(_StrictRequest):
    assigneeId: Optional[str] = ""


class AssignSprintRequest(_StrictRequest):
    sprintId: Optional[str] = None


class LogWorkRequest(_StrictRequest):
    durationMinutes: Any
    comment: Optional[str] = ""


class WipLimitsRequest(_StrictRequest):
    inProgressLimit: Any
    codeReviewLimit: Any


class CreateSprintRequest(_StrictRequest):
    name: str = Field(..., min_length=2, max_length=100)
    goal: str = Field("", max_length=300)
    startDate: str = ""
    endDate: str = ""
    activate: bool = True


class CreateCommentRequest(_StrictRequest):
    body: str = Field(..., min_length=1, max_length=2000)


class ChatMessageRequest(_StrictRequest):
    channel: str = Field("general", min_length=1, max_length=128)
    recipientId: Optional[str] = ""
    body: str = Field(..., min_length=1, max_length=4000)


class NoteUpsertRequest(_StrictRequest):
    id: Optional[str] = None
    title: str = Field(..., min_length=1, max_length=160)
    content: str = Field("", max_length=8000)


def serialize_user(user: User) -> Dict[str, str]:
    """Преобразует доменную модель пользователя в безопасный публичный DTO."""
    return {
        "id": user.id,
        "username": user.username,
        "fullName": user.full_name,
        "role": user.role.value,
    }


def serialize_task(task: Task) -> Dict[str, Any]:
    """Преобразует иммутабельный объект Task в JSON-формат клиента."""
    return {
        "id": task.id,
        "issueKey": task.issue_key,
        "title": task.title,
        "description": task.description,
        "taskType": task.task_type.value,
        "priority": task.priority.value,
        "status": task.status.value,
        "creatorId": task.creator_id,
        "assigneeId": task.assignee_id or "",
        "sprintId": task.sprint_id or "",
        "estimatedMinutes": task.estimated_minutes,
        "spentMinutes": task.spent_minutes,
        "remainingMinutes": task.remaining_minutes,
    }


def serialize_worklog(wl: Worklog) -> Dict[str, Any]:
    """Преобразует Worklog в компактный JSON DTO для карточки задачи и табеля."""
    logged_short = wl.logged_at[11:16] if len(wl.logged_at) >= 16 else wl.logged_at  # noqa: PLR2004
    return {
        "id": wl.id,
        "taskId": wl.task_id,
        "userId": wl.user_id,
        "durationMinutes": wl.duration_minutes,
        "comment": wl.comment,
        "loggedAt": logged_short,
    }


def build_workspace_state(
    app: Any,
    *,
    online_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Формирует полный снимок состояния рабочего пространства для Web UI."""
    tasks = app.task_service.list_tasks()
    metrics = app.get_sprint_metrics(40.0)
    wip_limits = {
        st.value: app.task_service._wip_limits.get(st, 0) for st in TaskStatus
    }
    current_user = app.current_user
    current_uid = current_user.id if current_user else ""

    sprints: List[Dict[str, Any]] = []
    comments: List[Dict[str, Any]] = []
    attachments: List[Dict[str, Any]] = []
    personal_notes: List[Dict[str, Any]] = []
    active_sprint_id = ""
    sprint_name = "Sprint 01 — Основной поток"

    collab = getattr(app, "collab", None)
    if collab is not None:
        default_sprint = collab.ensure_default_sprint()
        sprints = collab.list_sprints()
        active_sprint_id = default_sprint["id"]
        sprint_name = default_sprint["name"]
        comments = collab.list_comments()
        attachments = collab.list_attachments()
        if current_uid:
            personal_notes = collab.list_notes(current_uid)

    return {
        "currentUserId": current_uid,
        "sprintName": sprint_name,
        "activeSprintId": active_sprint_id,
        "sprints": sprints,
        "sprintCapacityHours": 40,
        "taskCounter": app.task_service._task_counter,
        "wipLimits": wip_limits,
        "users": [serialize_user(u) for u in app.auth_service.list_users()],
        "onlineUserIds": online_ids or [],
        "tasks": [serialize_task(t) for t in reversed(tasks)],
        "worklogs": [serialize_worklog(w) for w in app.time_service.list_worklogs()],
        "comments": comments,
        "attachments": attachments,
        "personalNotes": personal_notes,
        "metrics": metrics,
        "auditLog": app.get_audit_log(),
        "canUndoDelete": bool(app.task_service._deleted_stack),
        "features": {
            "allowDemoSwitch": app.config.allow_demo_switch,
            "publicRegister": app.config.public_register,
            "environment": app.config.environment,
            "maxUploadMb": app.config.max_upload_mb,
        },
    }


def parse_enum(enum_cls: Any, raw_value: str, label: str) -> Any:
    """Безопасно преобразует строку в элемент Enum, иначе вызывает ValueError."""
    try:
        return enum_cls(str(raw_value).strip().upper())
    except ValueError as err:
        raise ValueError(f"Некорректное значение поля '{label}'.") from err


def parse_hours(raw_hours: Any) -> float:
    """Парсит оценку трудоемкости в часах с поддержкой запятой и защитой от bool."""
    if isinstance(raw_hours, bool):
        raise ValueError("Оценка трудоемкости не может быть логическим значением.")
    text = str(raw_hours).strip().replace(",", ".")
    return float(text)


def parse_strict_int(raw_val: Any, label: str) -> int:
    """Парсит целое число с явным запретом bool и нечисловых строк."""
    if isinstance(raw_val, bool):
        raise ValueError(f"Поле '{label}' должно быть целым числом.")
    if isinstance(raw_val, float) and not raw_val.is_integer():
        raise ValueError(f"Поле '{label}' должно быть целым числом.")
    return int(str(raw_val).strip()) if isinstance(raw_val, str) else int(raw_val)
