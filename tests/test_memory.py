"""SQLite-backed unit tests for memory services and task CRUD."""

from memory.service import MemoryService
from planner.task import TaskPriority


def test_conversation_storage_and_search(tmp_path) -> None:
    """Conversation history persists and supports keyword lookup."""
    memory = MemoryService(tmp_path / "memory.db")
    memory.conversations.save_conversation("Hello Jarvis", "Hello")

    assert len(memory.conversations.get_recent_conversations()) == 1
    assert memory.conversations.search_conversations("Jarvis")[0].user_message == "Hello Jarvis"
    assert memory.conversations.delete_history() == 1


def test_notes_crud(tmp_path) -> None:
    """Notes can be created, updated, searched, and deleted."""
    memory = MemoryService(tmp_path / "memory.db")
    note = memory.notes.create_note("Interview", "Monday")
    updated = memory.notes.update_note(note.id, "Interview", "Tuesday")

    assert updated is not None and updated.content == "Tuesday"
    assert len(memory.notes.search_notes("Tuesday")) == 1
    assert memory.notes.delete_note(note.id) is True


def test_preferences_and_memory_question(tmp_path) -> None:
    """Preferences answer supported personal-memory questions locally."""
    memory = MemoryService(tmp_path / "memory.db")
    memory.preferences.set_preference("user_name", "Alex")

    assert memory.preferences.get_preference("user_name").value == "Alex"
    assert memory.resolve_memory_question("What is my name?") == "Your name is Alex."


def test_task_crud(tmp_path) -> None:
    """Tasks support creation, update, completion, filtering, and deletion."""
    memory = MemoryService(tmp_path / "memory.db")
    task = memory.create_task("Write tests", priority=TaskPriority.HIGH)
    updated = memory.update_task(task.id, "Write better tests", "Add coverage", TaskPriority.MEDIUM)

    assert updated is not None and updated.title == "Write better tests"
    assert memory.complete_task(task.id).completed is True
    assert memory.list_tasks(include_completed=False) == []
    assert memory.delete_task(task.id) is True
