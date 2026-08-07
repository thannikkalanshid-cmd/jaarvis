"""Manual demonstration of persistent memory and non-executing planning."""

import logging

from core.config import get_settings
from core.logging import configure_logging
from memory.service import MemoryService
from planner.planner import TaskPlanner
from planner.task import TaskPriority


logger = logging.getLogger(__name__)


def run_demo() -> None:
    """Store and retrieve one example of each Milestone 5 capability."""
    settings = get_settings()
    configure_logging(settings)
    memory = MemoryService(settings.memory_database_path)

    note = memory.notes.create_note("Interview", "I have an interview on Monday.")
    logger.info("Saved note: %s", note.title)
    logger.info("Retrieved notes: %s", [item.title for item in memory.notes.search_notes("interview")])

    memory.conversations.save_conversation("What is my name?", "I do not know your name yet.")
    logger.info("Retrieved conversations: %s", len(memory.conversations.get_recent_conversations()))

    memory.preferences.set_preference("user_name", "Alex")
    preference = memory.preferences.get_preference("user_name")
    logger.info("Retrieved preference: %s", preference.value if preference else "missing")

    memory.create_task("Prepare interview", "Review company background", TaskPriority.HIGH)
    logger.info("Pending tasks: %s", [task.title for task in memory.list_tasks(False)])

    plan = TaskPlanner().create_plan("Create a Django project and open it in VS Code.")
    logger.info("Generated plan: %s", [step.title for step in plan.steps])


if __name__ == "__main__":
    run_demo()
