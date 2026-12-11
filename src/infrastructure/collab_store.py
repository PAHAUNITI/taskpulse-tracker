"""
Слой постоянного хранения для командного взаимодействия:
спринты, комментарии к задачам, файловые вложения, чаты (общий и 1-на-1 DM) и личные заметки.
"""

import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from src.domain.contracts import SprintStatus
from src.infrastructure.database import SQLiteStorage

DEFAULT_SPRINT_ID = "spr_default"
DEFAULT_SPRINT_NAME = "Sprint 01 — Основной поток"
DEFAULT_SPRINT_GOAL = "Разработка и доставка командных задач в релиз"
MAX_CHAT_LIMIT = 150


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def dm_channel_id(user_a: str, user_b: str) -> str:
    """Формирует канонический идентификатор личного канала для пары пользователей."""
    first, second = sorted([user_a, user_b])
    return f"dm:{first}:{second}"


class CollabStore:
    """Модульный репозиторий SQLite для коллаборации команды."""

    def __init__(self, storage: SQLiteStorage) -> None:
        self._storage = storage

    @property
    def _conn(self) -> sqlite3.Connection:
        return self._storage._conn

    @property
    def _lock(self):
        return self._storage._lock

    # ---------- Sprints ----------

    def ensure_default_sprint(self) -> Dict[str, Any]:
        """Гарантирует наличие хотя бы одного активного спринта в системе."""
        with self._lock:
            existing = self.list_sprints()
            if existing:
                active = [s for s in existing if s["status"] == SprintStatus.ACTIVE.value]
                return active[0] if active else existing[0]
            now_date = datetime.now(timezone.utc).date().isoformat()
            self._conn.execute(
                """
                INSERT INTO sprints (id, name, goal, status, start_date, end_date, is_default,
                                     created_at)
                VALUES (?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (
                    DEFAULT_SPRINT_ID,
                    DEFAULT_SPRINT_NAME,
                    DEFAULT_SPRINT_GOAL,
                    SprintStatus.ACTIVE.value,
                    now_date,
                    now_date,
                    _now_iso(),
                ),
            )
            self._conn.execute(
                "UPDATE tasks SET sprint_id = ? WHERE sprint_id IS NULL OR sprint_id = ''",
                (DEFAULT_SPRINT_ID,),
            )
            self._conn.commit()
            return self.get_sprint(DEFAULT_SPRINT_ID)  # type: ignore[return-value]

    @staticmethod
    def _row_to_sprint(row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "id": row["id"],
            "name": row["name"],
            "goal": row["goal"],
            "status": row["status"],
            "startDate": row["start_date"],
            "endDate": row["end_date"],
            "isDefault": bool(row["is_default"]),
            "createdAt": row["created_at"],
        }

    def list_sprints(self) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM sprints ORDER BY is_default DESC, created_at ASC"
            ).fetchall()
        return [self._row_to_sprint(r) for r in rows]

    def get_sprint(self, sprint_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            row = self._conn.execute("SELECT * FROM sprints WHERE id = ?", (sprint_id,)).fetchone()
        return self._row_to_sprint(row) if row else None

    def create_sprint(
        self,
        name: str,
        goal: str,
        start_date: str,
        end_date: str,
        *,
        activate: bool = True,
    ) -> Dict[str, Any]:
        sid = f"spr_{uuid.uuid4().hex[:8]}"
        status_val = SprintStatus.ACTIVE.value if activate else SprintStatus.PLANNING.value
        with self._lock:
            if activate:
                self._conn.execute(
                    "UPDATE sprints SET status = ? WHERE status = ?",
                    (SprintStatus.COMPLETED.value, SprintStatus.ACTIVE.value),
                )
            self._conn.execute(
                """
                INSERT INTO sprints (id, name, goal, status, start_date, end_date, is_default,
                                     created_at)
                VALUES (?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (sid, name, goal, status_val, start_date, end_date, _now_iso()),
            )
            self._conn.commit()
        return self.get_sprint(sid)  # type: ignore[return-value]

    def activate_sprint(self, sprint_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            target = self.get_sprint(sprint_id)
            if not target:
                return None
            self._conn.execute(
                "UPDATE sprints SET status = ? WHERE status = ?",
                (SprintStatus.COMPLETED.value, SprintStatus.ACTIVE.value),
            )
            self._conn.execute(
                "UPDATE sprints SET status = ? WHERE id = ?",
                (SprintStatus.ACTIVE.value, sprint_id),
            )
            self._conn.commit()
        return self.get_sprint(sprint_id)

    # ---------- Task Comments ----------

    @staticmethod
    def _row_to_comment(row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "id": row["id"],
            "taskId": row["task_id"],
            "authorId": row["author_id"],
            "body": row["body"],
            "createdAt": row["created_at"],
        }

    def list_comments(self, task_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._lock:
            if task_id:
                rows = self._conn.execute(
                    "SELECT * FROM task_comments WHERE task_id = ? ORDER BY created_at ASC",
                    (task_id,),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    """
                    SELECT c.* FROM task_comments c
                    JOIN tasks t ON c.task_id = t.id
                    WHERE t.deleted = 0
                    ORDER BY c.created_at ASC
                    """
                ).fetchall()
        return [self._row_to_comment(r) for r in rows]

    def add_comment(self, task_id: str, author_id: str, body: str) -> Dict[str, Any]:
        cid = f"cmt_{uuid.uuid4().hex[:8]}"
        ts = _now_iso()
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO task_comments (id, task_id, author_id, body, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (cid, task_id, author_id, body, ts),
            )
            self._conn.commit()
        return {"id": cid, "taskId": task_id, "authorId": author_id, "body": body, "createdAt": ts}

    def get_comment(self, comment_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM task_comments WHERE id = ?", (comment_id,)
            ).fetchone()
        return self._row_to_comment(row) if row else None

    def delete_comment(self, comment_id: str) -> bool:
        with self._lock:
            cur = self._conn.execute("DELETE FROM task_comments WHERE id = ?", (comment_id,))
            self._conn.commit()
            return cur.rowcount > 0

    # ---------- Task Attachments ----------

    @staticmethod
    def _row_to_attachment(row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "id": row["id"],
            "taskId": row["task_id"],
            "uploaderId": row["uploader_id"],
            "originalName": row["original_name"],
            "storedName": row["stored_name"],
            "mimeType": row["mime_type"],
            "sizeBytes": int(row["size_bytes"]),
            "createdAt": row["created_at"],
        }

    def list_attachments(self, task_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._lock:
            if task_id:
                rows = self._conn.execute(
                    "SELECT * FROM task_attachments WHERE task_id = ? ORDER BY created_at DESC",
                    (task_id,),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    """
                    SELECT a.* FROM task_attachments a
                    JOIN tasks t ON a.task_id = t.id
                    WHERE t.deleted = 0
                    ORDER BY a.created_at DESC
                    """
                ).fetchall()
        return [self._row_to_attachment(r) for r in rows]

    def get_attachment(self, att_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM task_attachments WHERE id = ?", (att_id,)
            ).fetchone()
        return self._row_to_attachment(row) if row else None

    def add_attachment(
        self,
        task_id: str,
        uploader_id: str,
        original_name: str,
        stored_name: str,
        mime_type: str,
        size_bytes: int,
    ) -> Dict[str, Any]:
        aid = f"att_{uuid.uuid4().hex[:8]}"
        ts = _now_iso()
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO task_attachments (
                    id, task_id, uploader_id, original_name, stored_name,
                    mime_type, size_bytes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (aid, task_id, uploader_id, original_name, stored_name, mime_type, size_bytes, ts),
            )
            self._conn.commit()
        return {
            "id": aid,
            "taskId": task_id,
            "uploaderId": uploader_id,
            "originalName": original_name,
            "storedName": stored_name,
            "mimeType": mime_type,
            "sizeBytes": size_bytes,
            "createdAt": ts,
        }

    def delete_attachment(self, att_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            row = self.get_attachment(att_id)
            if not row:
                return None
            self._conn.execute("DELETE FROM task_attachments WHERE id = ?", (att_id,))
            self._conn.commit()
            return row

    # ---------- Chat Messages ----------

    @staticmethod
    def _row_to_msg(row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "id": row["id"],
            "channel": row["channel"],
            "senderId": row["sender_id"],
            "recipientId": row["recipient_id"] or "",
            "body": row["body"],
            "createdAt": row["created_at"],
        }

    def list_messages(self, channel: str, limit: int = MAX_CHAT_LIMIT) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT * FROM (
                    SELECT * FROM chat_messages WHERE channel = ? ORDER BY created_at DESC LIMIT ?
                ) ORDER BY created_at ASC
                """,
                (channel, limit),
            ).fetchall()
        return [self._row_to_msg(r) for r in rows]

    def add_message(
        self, channel: str, sender_id: str, body: str, recipient_id: str = ""
    ) -> Dict[str, Any]:
        mid = f"msg_{uuid.uuid4().hex[:8]}"
        ts = _now_iso()
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO chat_messages (id, channel, sender_id, recipient_id, body, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (mid, channel, sender_id, recipient_id or None, body, ts),
            )
            self._conn.commit()
        return {
            "id": mid,
            "channel": channel,
            "senderId": sender_id,
            "recipientId": recipient_id or "",
            "body": body,
            "createdAt": ts,
        }

    # ---------- Personal Notes ----------

    @staticmethod
    def _row_to_note(row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "id": row["id"],
            "userId": row["user_id"],
            "title": row["title"],
            "content": row["content"],
            "updatedAt": row["updated_at"],
        }

    def list_notes(self, user_id: str) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM personal_notes WHERE user_id = ? ORDER BY updated_at DESC",
                (user_id,),
            ).fetchall()
        return [self._row_to_note(r) for r in rows]

    def upsert_note(
        self, user_id: str, title: str, content: str, note_id: Optional[str] = None
    ) -> Dict[str, Any]:
        nid = note_id or f"note_{uuid.uuid4().hex[:8]}"
        ts = _now_iso()
        with self._lock:
            existing = self._conn.execute(
                "SELECT user_id FROM personal_notes WHERE id = ?", (nid,)
            ).fetchone()
            if existing and existing["user_id"] != user_id:
                raise PermissionError("Запрещено редактировать чужую заметку.")
            self._conn.execute(
                """
                INSERT INTO personal_notes (id, user_id, title, content, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    content = excluded.content,
                    updated_at = excluded.updated_at
                """,
                (nid, user_id, title, content, ts),
            )
            self._conn.commit()
        return {"id": nid, "userId": user_id, "title": title, "content": content, "updatedAt": ts}

    def delete_note(self, note_id: str, user_id: str) -> bool:
        with self._lock:
            cur = self._conn.execute(
                "DELETE FROM personal_notes WHERE id = ? AND user_id = ?",
                (note_id, user_id),
            )
            self._conn.commit()
            return cur.rowcount > 0
