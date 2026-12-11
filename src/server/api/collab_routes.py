"""
Коллаборативный REST API роутер TaskPulse:
спринты, взятие задачи себе (claim), комментарии и правки, безопасная загрузка файлов,
командный и личные чаты (1-на-1 DM) и персональные заметки.
"""

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Any, Dict, Set, Tuple

from fastapi import APIRouter, File, Request, UploadFile
from fastapi.responses import FileResponse

from src.domain.contracts import UserRole
from src.domain.exceptions import (
    AuthenticationError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)
from src.domain.validators import ensure_not_observer, require_non_empty_string
from src.infrastructure.collab_store import dm_channel_id
from src.server.api.context import (
    emit_realtime,
    get_collab_store,
    resolve_request_session,
    run_locked_for_request,
)
from src.server.api.schemas import (
    AssignSprintRequest,
    ChatMessageRequest,
    CreateCommentRequest,
    CreateSprintRequest,
    NoteUpsertRequest,
    build_workspace_state,
    serialize_task,
)

collab_router = APIRouter(prefix="/api", tags=["TaskPulse Collaboration API"])

ALLOWED_EXTENSIONS: Set[str] = {
    ".png", ".jpg", ".jpeg", ".webp", ".gif",
    ".pdf", ".txt", ".md", ".csv", ".json", ".log", ".zip",
}
BYTES_PER_MB = 1024 * 1024
UPLOAD_CHUNK_BYTES = 65_536


def _online_ids(request: Request) -> list[str]:
    hub = getattr(request.app.state, "realtime", None)
    return hub.online_user_ids() if hub is not None else []


def _snapshot(request: Request, facade: Any) -> Dict[str, Any]:
    return build_workspace_state(facade, online_ids=_online_ids(request))


def _upload_root(facade: Any) -> Path:
    root = Path(facade.config.upload_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _is_privileged(role: UserRole) -> bool:
    return role in (UserRole.ADMINISTRATOR, UserRole.TEAM_LEAD)


def _resolve_chat_target(
    facade: Any, user_id: str, channel: str, recipient_id: str
) -> Tuple[str, str]:
    clean_rec = recipient_id.strip()
    if clean_rec:
        facade.auth_service.get_user(clean_rec)
        if clean_rec == user_id:
            raise ValidationError("Нельзя создать личный диалог с самим собой.")
        return dm_channel_id(user_id, clean_rec), clean_rec
    if channel == "general":
        return "general", ""
    if channel.startswith("dm:"):
        parts = channel.split(":")
        if len(parts) != 3 or user_id not in (parts[1], parts[2]):  # noqa: PLR2004
            raise PermissionDeniedError("Нет доступа к чужому личному диалогу.")
        other = parts[2] if parts[1] == user_id else parts[1]
        return channel, other
    raise ValidationError("Неизвестный канал чата.")


# ---------- Sprints ----------


@collab_router.post("/sprints")
def create_sprint(request: Request, body: CreateSprintRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        actor = facade.current_user
        facade.auth_service.verify_role_access(
            actor.role, {UserRole.ADMINISTRATOR, UserRole.TEAM_LEAD}
        )
        name = require_non_empty_string(body.name, "Название спринта", min_len=2, max_len=100)
        today = datetime.now(timezone.utc).date().isoformat()
        sprint = get_collab_store(facade).create_sprint(
            name=name,
            goal=body.goal.strip(),
            start_date=body.startDate.strip() or today,
            end_date=body.endDate.strip() or today,
            activate=body.activate,
        )
        facade.record_audit("INFO", f"Sprint created: {name} by {actor.username}")
        return {"ok": True, "sprint": sprint, "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


@collab_router.patch("/sprints/{sprint_id}/activate")
def activate_sprint(request: Request, sprint_id: str) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        actor = facade.current_user
        facade.auth_service.verify_role_access(
            actor.role, {UserRole.ADMINISTRATOR, UserRole.TEAM_LEAD}
        )
        activated = get_collab_store(facade).activate_sprint(sprint_id)
        if not activated:
            raise NotFoundError("Спринт не найден.")
        facade.record_audit("INFO", f"Active sprint switched to {activated['name']}")
        return {"ok": True, "sprint": activated, "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


# ---------- Claim & Task Sprint ----------


@collab_router.post("/tasks/{task_id}/claim")
def claim_task(request: Request, task_id: str) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        updated = facade.claim_ticket(task_id)
        return {"ok": True, "task": serialize_task(updated), "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


@collab_router.patch("/tasks/{task_id}/sprint")
def assign_task_sprint(
    request: Request, task_id: str, body: AssignSprintRequest
) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        sprint_id = body.sprintId.strip() if body.sprintId else None
        if sprint_id and not get_collab_store(facade).get_sprint(sprint_id):
            raise NotFoundError("Указанный спринт не найден.")
        updated = facade.assign_ticket_sprint(task_id, sprint_id)
        return {"ok": True, "task": serialize_task(updated), "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


# ---------- Comments ----------


@collab_router.post("/tasks/{task_id}/comments")
def add_task_comment(
    request: Request, task_id: str, body: CreateCommentRequest
) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        actor = facade.current_user
        ensure_not_observer(actor.role, "добавление комментариев")
        task = facade.task_service.find_task(task_id)
        clean_body = require_non_empty_string(body.body, "Комментарий", min_len=1, max_len=2000)
        comment = get_collab_store(facade).add_comment(task.id, actor.id, clean_body)
        facade.record_audit("INFO", f"Comment added on {task.issue_key} by {actor.username}")
        return {"ok": True, "comment": comment, "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


@collab_router.delete("/tasks/{task_id}/comments/{comment_id}")
def delete_task_comment(
    request: Request, task_id: str, comment_id: str
) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        actor = facade.current_user
        ensure_not_observer(actor.role, "удаление комментариев")
        facade.task_service.find_task(task_id)
        collab = get_collab_store(facade)
        existing = collab.get_comment(comment_id)
        if not existing:
            raise NotFoundError("Комментарий не найден.")
        if existing["authorId"] != actor.id and not _is_privileged(actor.role):
            raise PermissionDeniedError("Можно удалить только собственный комментарий.")
        collab.delete_comment(comment_id)
        return {"ok": True, "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


# ---------- Attachments ----------


@collab_router.post("/tasks/{task_id}/attachments")
async def upload_attachment(
    request: Request, task_id: str, file: Annotated[UploadFile, File()]
) -> Dict[str, Any]:
    lock = request.app.state.lock
    facade = request.app.state.facade
    with lock:
        actor, session = resolve_request_session(request, facade)
        if actor is None or session is None:
            raise AuthenticationError("Требуется авторизация для загрузки файлов.")
        ensure_not_observer(actor.role, "загрузка файлов")
        task = facade.task_service.find_task(task_id)

    orig_name = Path(file.filename or "file").name.strip()
    ext = Path(orig_name).suffix.lower()
    if not orig_name or ext not in ALLOWED_EXTENSIONS:
        allowed_txt = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise ValidationError(f"Запрещённый тип файла '{ext}'. Разрешены: {allowed_txt}")

    max_bytes = facade.config.max_upload_mb * BYTES_PER_MB
    stored_name = f"{uuid.uuid4().hex}{ext}"
    upload_root = _upload_root(facade)
    dest_path = (upload_root / stored_name).resolve()
    total = 0
    try:
        with dest_path.open("wb") as out_f:
            while chunk := await file.read(UPLOAD_CHUNK_BYTES):
                total += len(chunk)
                if total > max_bytes:
                    raise ValidationError(
                        f"Размер файла превышает лимит {facade.config.max_upload_mb} МБ."
                    )
                out_f.write(chunk)
        if total == 0:
            raise ValidationError("Нельзя загрузить пустой файл.")
    except Exception:
        dest_path.unlink(missing_ok=True)
        raise
    finally:
        await file.close()

    with lock, facade.use_session(actor, session):
        att = get_collab_store(facade).add_attachment(
            task_id=task.id,
            uploader_id=actor.id,
            original_name=orig_name,
            stored_name=stored_name,
            mime_type=file.content_type or "application/octet-stream",
            size_bytes=total,
        )
        facade.record_audit("INFO", f"File '{orig_name}' uploaded to {task.issue_key}")
        state = _snapshot(request, facade)
    emit_realtime(request, "board_updated", {"taskId": task.id})
    return {"ok": True, "attachment": att, "state": state}


@collab_router.get("/attachments/{att_id}/download")
def download_attachment(request: Request, att_id: str) -> FileResponse:
    lock = request.app.state.lock
    facade = request.app.state.facade
    with lock:
        user, session = resolve_request_session(request, facade)
        if not facade.config.allow_demo_switch and (user is None or session is None):
            raise AuthenticationError("Требуется авторизация для скачивания файла.")
        att = get_collab_store(facade).get_attachment(att_id)
        if not att:
            raise NotFoundError("Файл не найден.")
        upload_root = _upload_root(facade)
        file_path = (upload_root / att["storedName"]).resolve()
        if not file_path.is_file() or file_path.parent != upload_root:
            raise NotFoundError("Файл отсутствует на диске сервера.")
    return FileResponse(
        path=str(file_path),
        filename=att["originalName"],
        media_type="application/octet-stream",
        content_disposition_type="attachment",
    )


@collab_router.delete("/attachments/{att_id}")
def delete_attachment(request: Request, att_id: str) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        actor = facade.current_user
        ensure_not_observer(actor.role, "удаление вложений")
        collab = get_collab_store(facade)
        att = collab.get_attachment(att_id)
        if not att:
            raise NotFoundError("Вложение не найдено.")
        if att["uploaderId"] != actor.id and not _is_privileged(actor.role):
            raise PermissionDeniedError("Можно удалить только собственный файл.")
        collab.delete_attachment(att_id)
        target_path = (_upload_root(facade) / att["storedName"]).resolve()
        if target_path.parent == _upload_root(facade):
            target_path.unlink(missing_ok=True)
        facade.record_audit("WARN", f"Attachment '{att['originalName']}' deleted")
        return {"ok": True, "state": _snapshot(request, facade)}

    return run_locked_for_request(
        request, action, require_auth=True, realtime_event="board_updated"
    )


# ---------- Chats (Team + 1-on-1 DM) ----------


@collab_router.get("/chats/messages")
def get_chat_messages(
    request: Request, channel: str = "general", recipientId: str = ""
) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        actor = facade.current_user
        if actor is None:
            raise AuthenticationError("Требуется вход для чтения чатов.")
        resolved_ch, _ = _resolve_chat_target(facade, actor.id, channel.strip(), recipientId)
        msgs = get_collab_store(facade).list_messages(resolved_ch)
        return {"ok": True, "channel": resolved_ch, "messages": msgs}

    return run_locked_for_request(request, action, require_auth=False)


@collab_router.post("/chats/messages")
def post_chat_message(request: Request, body: ChatMessageRequest) -> Dict[str, Any]:
    lock = request.app.state.lock
    facade = request.app.state.facade
    with lock:
        actor, session = resolve_request_session(request, facade)
        if actor is None or session is None:
            raise AuthenticationError("Требуется авторизация для отправки сообщений.")
        with facade.use_session(actor, session):
            resolved_ch, other_uid = _resolve_chat_target(
                facade, actor.id, body.channel.strip(), body.recipientId or ""
            )
            clean_body = require_non_empty_string(body.body, "Сообщение", min_len=1, max_len=4000)
            msg = get_collab_store(facade).add_message(
                resolved_ch, actor.id, clean_body, recipient_id=other_uid
            )
    targets = {actor.id, other_uid} if other_uid else None
    emit_realtime(request, "chat_message", msg, target_user_ids=targets)
    return {"ok": True, "channel": resolved_ch, "message": msg}


# ---------- Personal Notes ----------


@collab_router.get("/notes")
def list_personal_notes(request: Request) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        actor = facade.current_user
        if actor is None:
            raise AuthenticationError("Требуется вход для доступа к заметкам.")
        return {"ok": True, "notes": get_collab_store(facade).list_notes(actor.id)}

    return run_locked_for_request(request, action, require_auth=False)


@collab_router.post("/notes")
def save_personal_note(request: Request, body: NoteUpsertRequest) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        actor = facade.current_user
        clean_title = require_non_empty_string(body.title, "Заголовок", min_len=1, max_len=160)
        try:
            note = get_collab_store(facade).upsert_note(
                actor.id, clean_title, body.content, note_id=body.id
            )
        except PermissionError as err:
            raise PermissionDeniedError(str(err)) from err
        return {"ok": True, "note": note, "notes": get_collab_store(facade).list_notes(actor.id)}

    return run_locked_for_request(request, action, require_auth=True)


@collab_router.delete("/notes/{note_id}")
def delete_personal_note(request: Request, note_id: str) -> Dict[str, Any]:
    def action(facade: Any) -> Dict[str, Any]:
        actor = facade.current_user
        get_collab_store(facade).delete_note(note_id, actor.id)
        return {"ok": True, "notes": get_collab_store(facade).list_notes(actor.id)}

    return run_locked_for_request(request, action, require_auth=True)
