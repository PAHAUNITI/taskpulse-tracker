"""
Слой постоянного хранения данных на базе встроенного SQLite (`sqlite3`).
Обеспечивает параметризованный SQL, транзакционность и сохранность состояния между запусками.
"""

import sqlite3
import threading
from pathlib import Path
from typing import List, Optional, Tuple

from src.domain.contracts import Task, TaskPriority, TaskStatus, TaskType, UserRole, Worklog
from src.domain.exceptions import StorageError
from src.modules.auth.service import DEFAULT_PBKDF2_ITERATIONS, UserCredentials


def resolve_sqlite_path(database_url: str) -> str:
    """Преобразует DATABASE_URL в путь файла SQLite или ':memory:'."""
    url = (database_url or "").strip()
    if not url or url == ":memory:" or url == "sqlite:///:memory:":
        return ":memory:"
    if url.startswith("sqlite:///"):
        return url[len("sqlite:///") :]
    if url.startswith("sqlite://"):
        return url[len("sqlite://") :]
    if url.endswith(".db") or url.endswith(".sqlite") or url.endswith(".sqlite3"):
        return url
    # Безопасный локальный fallback для не-SQLite URL (например, заготовка postgresql://)
    return "taskpulse.db"


class SQLiteStorage:
    """Потокобезопасное хранилище SQLite для пользователей, задач, ворклогов и настроек."""

    def __init__(self, database_url: str = "sqlite:///taskpulse.db") -> None:
        self.db_path = resolve_sqlite_path(database_url)
        if self.db_path != ":memory:":
            parent = Path(self.db_path).parent
            if str(parent) not in ("", "."):
                parent.mkdir(parents=True, exist_ok=True)

        self._lock = threading.RLock()
        try:
            self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self._conn.row_factory = sqlite3.Row
            self._init_schema()
        except sqlite3.Error as err:
            raise StorageError(f"Ошибка инициализации БД SQLite: {err}") from err

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.execute("PRAGMA foreign_keys = ON;")
            if self.db_path != ":memory:":
                self._conn.execute("PRAGMA journal_mode = WAL;")
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    username TEXT NOT NULL UNIQUE,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    iterations INTEGER NOT NULL,
                    role TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    issue_key TEXT NOT NULL UNIQUE,
                    project_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    task_type TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    status TEXT NOT NULL,
                    creator_id TEXT NOT NULL,
                    assignee_id TEXT,
                    sprint_id TEXT,
                    estimated_minutes INTEGER NOT NULL,
                    spent_minutes INTEGER NOT NULL,
                    remaining_minutes INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    deleted INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS worklogs (
                    id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    duration_minutes INTEGER NOT NULL,
                    comment TEXT NOT NULL,
                    logged_at TEXT NOT NULL,
                    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS app_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    entry TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS web_sessions (
                    token TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    expires_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS sprints (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    goal TEXT NOT NULL,
                    status TEXT NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    is_default INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS task_comments (
                    id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL,
                    author_id TEXT NOT NULL,
                    body TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
                );
                CREATE INDEX IF NOT EXISTS idx_comments_task
                    ON task_comments(task_id, created_at);
                CREATE TABLE IF NOT EXISTS task_attachments (
                    id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL,
                    uploader_id TEXT NOT NULL,
                    original_name TEXT NOT NULL,
                    stored_name TEXT NOT NULL,
                    mime_type TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
                );
                CREATE INDEX IF NOT EXISTS idx_attachments_task
                    ON task_attachments(task_id, created_at);
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id TEXT PRIMARY KEY,
                    channel TEXT NOT NULL,
                    sender_id TEXT NOT NULL,
                    recipient_id TEXT,
                    body TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_chat_channel_dt
                    ON chat_messages(channel, created_at);
                CREATE TABLE IF NOT EXISTS personal_notes (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_notes_user
                    ON personal_notes(user_id, updated_at);
                """
            )
            cols = {row[1] for row in self._conn.execute("PRAGMA table_info(tasks)").fetchall()}
            if "sprint_id" not in cols:
                self._conn.execute("ALTER TABLE tasks ADD COLUMN sprint_id TEXT")
            self._conn.commit()

    def close(self) -> None:
        """Закрывает соединение с SQLite и освобождает файл базы данных."""
        with self._lock:
            if getattr(self, "_conn", None) is not None:
                self._conn.close()
                self._conn = None  # type: ignore[assignment]

    # ---------- Users ----------

    def upsert_user(self, creds: UserCredentials, full_name: Optional[str] = None) -> None:
        resolved_name = full_name or creds.username.capitalize()
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO users (
                    id, username, full_name, email, password_hash, salt, iterations, role
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    username = excluded.username,
                    full_name = excluded.full_name,
                    email = excluded.email,
                    password_hash = excluded.password_hash,
                    salt = excluded.salt,
                    iterations = excluded.iterations,
                    role = excluded.role
                """,
                (
                    creds.id,
                    creds.username,
                    resolved_name,
                    creds.email,
                    creds.password_hash,
                    creds.salt,
                    creds.iterations or DEFAULT_PBKDF2_ITERATIONS,
                    creds.role.value,
                ),
            )
            self._conn.commit()

    def load_users(self) -> List[Tuple[UserCredentials, str]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT id, username, full_name, email, "
                "password_hash, salt, iterations, role FROM users"
            ).fetchall()
        result: List[Tuple[UserCredentials, str]] = []
        for row in rows:
            creds = UserCredentials(
                id=row["id"],
                username=row["username"],
                email=row["email"],
                password_hash=row["password_hash"],
                salt=row["salt"],
                role=UserRole(row["role"]),
                iterations=int(row["iterations"]),
            )
            result.append((creds, row["full_name"]))
        return result

    # ---------- Tasks ----------

    @staticmethod
    def _row_to_task(row: sqlite3.Row) -> Task:
        return Task(
            id=row["id"],
            issue_key=row["issue_key"],
            project_id=row["project_id"],
            title=row["title"],
            description=row["description"],
            task_type=TaskType(row["task_type"]),
            priority=TaskPriority(row["priority"]),
            status=TaskStatus(row["status"]),
            creator_id=row["creator_id"],
            assignee_id=row["assignee_id"],
            sprint_id=row["sprint_id"],
            estimated_minutes=int(row["estimated_minutes"]),
            spent_minutes=int(row["spent_minutes"]),
            remaining_minutes=int(row["remaining_minutes"]),
            created_at=row["created_at"],
        )

    def upsert_task(self, task: Task) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO tasks (
                    id, issue_key, project_id, title, description, task_type, priority,
                    status, creator_id, assignee_id, sprint_id,
                    estimated_minutes, spent_minutes, remaining_minutes, created_at, deleted
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                ON CONFLICT(id) DO UPDATE SET
                    status = excluded.status,
                    assignee_id = excluded.assignee_id,
                    sprint_id = excluded.sprint_id,
                    spent_minutes = excluded.spent_minutes,
                    remaining_minutes = excluded.remaining_minutes,
                    title = excluded.title,
                    description = excluded.description,
                    priority = excluded.priority,
                    task_type = excluded.task_type,
                    deleted = 0
                """,
                (
                    task.id,
                    task.issue_key,
                    task.project_id,
                    task.title,
                    task.description,
                    task.task_type.value,
                    task.priority.value,
                    task.status.value,
                    task.creator_id,
                    task.assignee_id,
                    task.sprint_id,
                    task.estimated_minutes,
                    task.spent_minutes,
                    task.remaining_minutes,
                    task.created_at,
                ),
            )
            self._conn.commit()

    def load_tasks(self) -> List[Task]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM tasks WHERE deleted = 0 ORDER BY rowid ASC"
            ).fetchall()
        return [self._row_to_task(r) for r in rows]

    def soft_delete_task(self, task_id: str) -> bool:
        with self._lock:
            cur = self._conn.execute(
                "UPDATE tasks SET deleted = 1 WHERE id = ? AND deleted = 0",
                (task_id,),
            )
            self._conn.commit()
            return cur.rowcount > 0

    def restore_task(self, task_id: str) -> Optional[Task]:
        with self._lock:
            cur = self._conn.execute(
                "UPDATE tasks SET deleted = 0 WHERE id = ? AND deleted = 1",
                (task_id,),
            )
            self._conn.commit()
            if cur.rowcount == 0:
                return None
            row = self._conn.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()
            return self._row_to_task(row) if row else None

    # ---------- Worklogs ----------

    def insert_worklog(self, wl: Worklog) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO worklogs (id, task_id, user_id, duration_minutes, comment, logged_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (wl.id, wl.task_id, wl.user_id, wl.duration_minutes, wl.comment, wl.logged_at),
            )
            self._conn.commit()

    def load_worklogs(self) -> List[Worklog]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT w.* FROM worklogs w
                JOIN tasks t ON w.task_id = t.id
                WHERE t.deleted = 0
                ORDER BY w.rowid DESC
                """
            ).fetchall()
        return [
            Worklog(
                id=r["id"],
                task_id=r["task_id"],
                user_id=r["user_id"],
                duration_minutes=int(r["duration_minutes"]),
                comment=r["comment"],
                logged_at=r["logged_at"],
            )
            for r in rows
        ]

    # ---------- Settings & Audit ----------

    def get_setting(self, key: str, default: Optional[str] = None) -> Optional[str]:
        with self._lock:
            row = self._conn.execute(
                "SELECT value FROM app_settings WHERE key = ?",
                (key,),
            ).fetchone()
            return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO app_settings (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (key, value),
            )
            self._conn.commit()

    def append_audit(self, entry: str) -> None:
        with self._lock:
            self._conn.execute("INSERT INTO audit_logs (entry) VALUES (?)", (entry,))
            self._conn.commit()

    def load_audit(self, limit: int = 30) -> List[str]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT entry FROM audit_logs ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [r["entry"] for r in rows]

    # ---------- Web Sessions ----------

    def save_web_session(self, token: str, user_id: str, expires_at_iso: str) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO web_sessions (token, user_id, expires_at) VALUES (?, ?, ?)
                ON CONFLICT(token) DO UPDATE SET
                    user_id = excluded.user_id,
                    expires_at = excluded.expires_at
                """,
                (token, user_id, expires_at_iso),
            )
            self._conn.commit()

    def get_web_session(self, token: str) -> Optional[Tuple[str, str]]:
        with self._lock:
            row = self._conn.execute(
                "SELECT user_id, expires_at FROM web_sessions WHERE token = ?",
                (token,),
            ).fetchone()
            return (row["user_id"], row["expires_at"]) if row else None

    def delete_web_session(self, token: str) -> None:
        with self._lock:
            self._conn.execute("DELETE FROM web_sessions WHERE token = ?", (token,))
            self._conn.commit()

    def reset_workspace(self) -> None:
        """Полностью очищает таблицы рабочего пространства перед повторным демо-заполнением."""
        with self._lock:
            self._conn.executescript(
                """
                DELETE FROM task_attachments;
                DELETE FROM task_comments;
                DELETE FROM chat_messages;
                DELETE FROM personal_notes;
                DELETE FROM sprints;
                DELETE FROM web_sessions;
                DELETE FROM worklogs;
                DELETE FROM tasks;
                DELETE FROM users;
                DELETE FROM app_settings;
                DELETE FROM audit_logs;
                """
            )
            self._conn.commit()
