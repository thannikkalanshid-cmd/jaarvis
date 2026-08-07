"""SQLite persistence operations for conversations, notes, preferences, and tasks."""

import logging
from datetime import datetime, timezone

from memory.database import Database
from memory.models import ConversationRecord, Note, Preference
from planner.task import Task, TaskPriority


logger = logging.getLogger(__name__)


class MemoryRepository:
    """Repository containing parameterized SQL and record mapping only."""

    def __init__(self, database: Database) -> None:
        self._database = database

    def save_conversation(self, user_message: str, assistant_response: str) -> ConversationRecord:
        now = self._now()
        with self._database.connection() as connection:
            cursor = connection.execute(
                "INSERT INTO conversation_history (user_message, assistant_response, created_at) VALUES (?, ?, ?)",
                (user_message, assistant_response, now),
            )
        logger.info("Saved conversation record")
        return ConversationRecord(cursor.lastrowid, user_message, assistant_response, self._parse_datetime(now))

    def get_recent_conversations(self, limit: int) -> list[ConversationRecord]:
        with self._database.connection() as connection:
            rows = connection.execute(
                "SELECT * FROM conversation_history ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [self._conversation_from_row(row) for row in rows]

    def search_conversations(self, keyword: str) -> list[ConversationRecord]:
        pattern = f"%{keyword}%"
        with self._database.connection() as connection:
            rows = connection.execute(
                "SELECT * FROM conversation_history WHERE user_message LIKE ? OR assistant_response LIKE ? ORDER BY id DESC",
                (pattern, pattern),
            ).fetchall()
        return [self._conversation_from_row(row) for row in rows]

    def delete_history(self) -> int:
        with self._database.connection() as connection:
            cursor = connection.execute("DELETE FROM conversation_history")
        logger.info("Deleted %s conversation records", cursor.rowcount)
        return cursor.rowcount

    def create_note(self, title: str, content: str) -> Note:
        now = self._now()
        with self._database.connection() as connection:
            cursor = connection.execute(
                "INSERT INTO notes (title, content, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (title, content, now, now),
            )
        logger.info("Created note: %s", title)
        return Note(cursor.lastrowid, title, content, self._parse_datetime(now), self._parse_datetime(now))

    def update_note(self, note_id: int, title: str, content: str) -> Note | None:
        now = self._now()
        with self._database.connection() as connection:
            connection.execute(
                "UPDATE notes SET title = ?, content = ?, updated_at = ? WHERE id = ?",
                (title, content, now, note_id),
            )
            row = connection.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        return self._note_from_row(row) if row else None

    def delete_note(self, note_id: int) -> bool:
        with self._database.connection() as connection:
            cursor = connection.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        return cursor.rowcount > 0

    def search_notes(self, keyword: str) -> list[Note]:
        pattern = f"%{keyword}%"
        with self._database.connection() as connection:
            rows = connection.execute(
                "SELECT * FROM notes WHERE title LIKE ? OR content LIKE ? ORDER BY updated_at DESC",
                (pattern, pattern),
            ).fetchall()
        return [self._note_from_row(row) for row in rows]

    def list_notes(self) -> list[Note]:
        with self._database.connection() as connection:
            rows = connection.execute("SELECT * FROM notes ORDER BY updated_at DESC").fetchall()
        return [self._note_from_row(row) for row in rows]

    def set_preference(self, key: str, value: str) -> Preference:
        now = self._now()
        with self._database.connection() as connection:
            connection.execute(
                "INSERT INTO preferences (key, value, updated_at) VALUES (?, ?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
                (key, value, now),
            )
        logger.info("Set preference: %s", key)
        return Preference(key, value, self._parse_datetime(now))

    def get_preference(self, key: str) -> Preference | None:
        with self._database.connection() as connection:
            row = connection.execute("SELECT * FROM preferences WHERE key = ?", (key,)).fetchone()
        return self._preference_from_row(row) if row else None

    def create_task(self, title: str, description: str, priority: TaskPriority) -> Task:
        now = self._now()
        with self._database.connection() as connection:
            cursor = connection.execute(
                "INSERT INTO tasks (title, description, completed, priority, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                (title, description, False, priority.value, now, now),
            )
        logger.info("Created task: %s", title)
        return Task(cursor.lastrowid, title, description, False, priority, self._parse_datetime(now), self._parse_datetime(now))

    def update_task(self, task_id: int, title: str, description: str, priority: TaskPriority) -> Task | None:
        now = self._now()
        with self._database.connection() as connection:
            connection.execute(
                "UPDATE tasks SET title = ?, description = ?, priority = ?, updated_at = ? WHERE id = ?",
                (title, description, priority.value, now, task_id),
            )
            row = connection.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return self._task_from_row(row) if row else None

    def complete_task(self, task_id: int) -> Task | None:
        now = self._now()
        with self._database.connection() as connection:
            connection.execute("UPDATE tasks SET completed = 1, updated_at = ? WHERE id = ?", (now, task_id))
            row = connection.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return self._task_from_row(row) if row else None

    def delete_task(self, task_id: int) -> bool:
        with self._database.connection() as connection:
            cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return cursor.rowcount > 0

    def list_tasks(self, include_completed: bool = True) -> list[Task]:
        query = "SELECT * FROM tasks"
        parameters: tuple[object, ...] = ()
        if not include_completed:
            query += " WHERE completed = 0"
        query += " ORDER BY completed ASC, created_at DESC"
        with self._database.connection() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [self._task_from_row(row) for row in rows]

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _parse_datetime(value: str) -> datetime:
        return datetime.fromisoformat(value)

    def _conversation_from_row(self, row: object) -> ConversationRecord:
        return ConversationRecord(row["id"], row["user_message"], row["assistant_response"], self._parse_datetime(row["created_at"]))

    def _note_from_row(self, row: object) -> Note:
        return Note(row["id"], row["title"], row["content"], self._parse_datetime(row["created_at"]), self._parse_datetime(row["updated_at"]))

    def _preference_from_row(self, row: object) -> Preference:
        return Preference(row["key"], row["value"], self._parse_datetime(row["updated_at"]))

    def _task_from_row(self, row: object) -> Task:
        return Task(row["id"], row["title"], row["description"], bool(row["completed"]), TaskPriority(row["priority"]), self._parse_datetime(row["created_at"]), self._parse_datetime(row["updated_at"]))
