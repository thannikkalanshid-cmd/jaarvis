"""Facade that composes all memory capabilities for application consumers."""

import logging
from pathlib import Path

from memory.conversation import ConversationMemory
from memory.database import Database
from memory.notes import NotesMemory
from memory.preferences import PreferencesMemory
from memory.repository import MemoryRepository
from planner.task import Task, TaskPriority


logger = logging.getLogger(__name__)


class MemoryService:
    """Single injected entry point for persistent user memory and tasks."""

    def __init__(self, database_path: Path) -> None:
        repository = MemoryRepository(Database(database_path))
        self.conversations = ConversationMemory(repository)
        self.notes = NotesMemory(repository)
        self.preferences = PreferencesMemory(repository)
        self._repository = repository

    def create_task(self, title: str, description: str = "", priority: TaskPriority = TaskPriority.MEDIUM) -> Task:
        return self._repository.create_task(title, description, priority)

    def update_task(self, task_id: int, title: str, description: str, priority: TaskPriority) -> Task | None:
        return self._repository.update_task(task_id, title, description, priority)

    def delete_task(self, task_id: int) -> bool:
        return self._repository.delete_task(task_id)

    def complete_task(self, task_id: int) -> Task | None:
        return self._repository.complete_task(task_id)

    def list_tasks(self, include_completed: bool = True) -> list[Task]:
        return self._repository.list_tasks(include_completed)

    def resolve_memory_question(self, user_text: str) -> str | None:
        """Answer supported personal-memory questions without an LLM request."""
        text = user_text.strip().lower()
        if "my name" in text:
            preference = self.preferences.get_preference("user_name")
            return f"Your name is {preference.value}." if preference else "I do not know your name yet."
        if "what notes" in text or "my notes" in text:
            notes = self.notes.list_notes()
            if not notes:
                return "You do not have any saved notes."
            return "Your notes: " + "; ".join(note.title for note in notes)
        if "tasks are pending" in text or "pending tasks" in text:
            tasks = self.list_tasks(include_completed=False)
            if not tasks:
                return "You have no pending tasks."
            return "Pending tasks: " + "; ".join(task.title for task in tasks)
        if "project am i working on" in text:
            preference = self.preferences.get_preference("current_project")
            return (
                f"You are working on {preference.value}."
                if preference
                else "I do not know which project you are working on yet."
            )
        return None
